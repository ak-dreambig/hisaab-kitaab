"""KPRA RAG retriever: TF-IDF (BM25-like) primary, dense embeddings optional.
Default retrieval filters to status=current (canonical 2026 law first).
Past-period questions ("in 2024", "before 2025", "in 2019") lift the filter
and include superseded / historical chunks whose effective range covers it.
No API key needed. No LLM needed for retrieval.
"""
import json, pathlib, pickle, re
import numpy as np

from query_norm import normalize_query
from onnx_embed import get_onnx_encoder

BASE = pathlib.Path(__file__).parent
CHUNKS = BASE / "chunks.jsonl"
TFIDF_PKL = BASE / "tfidf_vectorizer.pkl"
TFIDF_NPZ = BASE / "tfidf_matrix.npz"
EMB_NPZ = BASE / "embeddings.npz"

PAST_RE = re.compile(r'\b(?:19|20)\d\d\b')
PRIORITY_W = {1: 1.0, 2: 0.92, 3: 0.82, 4: 0.65}

# Query expansion: legal synonyms the corpus uses instead of the asker's words.
EXPAND = {
    "withhold": "withholding agent deduct withheld",
    "withholding": "withholding agent deduct withheld",
    "rate": "percent per cent rate of tax",
    "restaurant": "restaurant hotel catering RIMS",
    "register": "registration registered person KNTN",
    "registration": "registration registered person KNTN",
    "return": "return due date 18th monthly return",
    "penalty": "penalty offences section 53",
    "late": "default surcharge penalty late",
    "appeal": "appeal Collector Appeals Tribunal",
    "audit": "audit special audit",
    "surcharge": "default surcharge section 54",
    "invoice": "invoice RIMS e-invoicing",
    "input tax": "input tax adjustment",
    "exempt": "exemption First Schedule exempt",
    "freelancer": "registration person service provider",
    "threshold": "registration requirement",
    "double tax": "place of supply origin",
    "stay": "stay recovery deposit tax demand",
    # place of supply / cross-province (s.4 is the answer; the corpus
    # never uses the phrase "place of supply", it says "origin" and
    # "reverse charge", so the expansion has to bridge that gap)
    "place of supply": "origin reverse charge place of business province taxable service",
    "origin": "origin reverse charge place of business",
    "reverse charge": "origin reverse charge recipient liable",
    "lahore": "Punjab PRA place of business origin province",
    "punjab": "Punjab PRA place of business origin province",
    "sindh": "Sindh SRB place of business origin province",
    "pra": "Punjab PRA place of business origin province",
    "srb": "Sindh SRB place of business origin province",
    "export": "export foreign exchange First Schedule exempt",
    "foreign exchange": "export foreign exchange First Schedule exempt",
    "rent": "rent immovable property Second Schedule",
    "input tax credit not allowed": "input tax credit not allowed section 17",
    "input tax": "input tax adjustment credit",
    "rims": "RIMS e-invoicing QR code restaurant invoice",
    "qr code": "RIMS e-invoicing QR code restaurant invoice",
    "telecom": "telecommunication services not subject to withholding",
    "tax payable": "origin reverse charge place of supply province resident",
}

_ST_MODEL = None


def _get_onnx_query_vector(query):
    """Query vector from the ONNX MiniLM encoder (rag/onnx/model.onnx),
    or None when the encoder cannot load or encode. The ONNX path is
    the only dense path: sentence-transformers needs torch (about
    800 MB RAM) and cannot run on the Render free tier, so it is not
    used here at all."""
    encoder = get_onnx_encoder()
    if encoder is None:
        return None
    return encoder.encode(query)[0]

def load_chunks():
    return [json.loads(l) for l in open(CHUNKS, encoding="utf-8")]

def build_tfidf(chunks):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from scipy import sparse
    vec = TfidfVectorizer(sublinear_tf=True, ngram_range=(1, 2), min_df=2,
                          max_features=60000, stop_words="english")
    mat = vec.fit_transform([c["search_text"] for c in chunks])
    with open(TFIDF_PKL, "wb") as f:
        pickle.dump(vec, f)
    sparse.save_npz(TFIDF_NPZ, mat)
    return vec, mat

def load_tfidf():
    from scipy import sparse
    with open(TFIDF_PKL, "rb") as f:
        vec = pickle.load(f)
    return vec, sparse.load_npz(TFIDF_NPZ)

class Retriever:
    def __init__(self):
        self.chunks = load_chunks()
        if TFIDF_PKL.exists() and TFIDF_NPZ.exists():
            self.vec, self.mat = load_tfidf()
        else:
            self.vec, self.mat = build_tfidf(self.chunks)
        self.emb = None
        self.emb_ids = None
        if EMB_NPZ.exists():
            try:
                z = np.load(EMB_NPZ, allow_pickle=True)
                if str(z["model"]) != "tfidf-fallback":
                    self.emb = z["vectors"].astype(np.float32)
                    self.emb_ids = list(z["chunk_ids"])
            except Exception:
                self.emb = None

    def _past_year(self, query):
        years = [int(y) for y in PAST_RE.findall(query)]
        return min(years) if years else None

    def search(self, query, k=5, include_past=None, mode=None):
        """mode: 'tfidf' (sparse only), 'dense' (embeddings only),
        'blend' (50/50). Default is TF-IDF only: on the 25 formal eval
        questions TF-IDF scored 25/25, blend 24/25, dense 21/25. On
        messy real-user prompts the order reverses (blend 15/15,
        TF-IDF 9/15, dense 15/15), so the live backend defaults to
        blend (see services.run_ask); the CLI keeps TF-IDF here. The
        dense vector comes from the ONNX MiniLM encoder, never from
        sentence-transformers, so blend works on the Render free tier.
        If ONNX encoding fails, the search falls back to TF-IDF only
        and logs the failure; it never raises for a bad encoder."""
        from sklearn.metrics.pairwise import cosine_similarity
        # Normalise first (misspellings fixed, "1 lac" expanded to its
        # rupee value), so a colloquial question matches the same
        # chunks as the formal wording. Years are unaffected.
        query = normalize_query(query)
        year = self._past_year(query)
        if include_past is None:
            include_past = year is not None
        qtext = query
        qlow = query.lower()
        for key, extra in EXPAND.items():
            if key in qlow:
                qtext += " " + extra
        q = self.vec.transform([qtext])
        qlow_expanded = qtext.lower()
        scores = cosine_similarity(q, self.mat)[0]
        # Dense re-rank if embeddings exist: 50/50 blend, or dense-only
        # when mode='dense'. The query vector comes from the ONNX
        # encoder; on any failure the search falls back to TF-IDF only.
        if mode is None:
            mode = "tfidf"
        if mode in ("blend", "dense") and self.emb is not None:
            try:
                qv = _get_onnx_query_vector(query)
            except Exception as e:  # noqa: BLE001 - encoder failure is not fatal
                print(f"ONNX query encoding failed ({type(e).__name__}: {e}), "
                      "using TF-IDF only.")
                qv = None
            if qv is not None:
                dense = self.emb @ qv
                scores = dense if mode == "dense" else 0.5 * scores + 0.5 * dense
        # Title overlap uses the EXPANDED query: "export" expands to
        # "First Schedule exempt", so First Schedule chunks get the boost.
        qtokens = set(re.findall(r'[a-z]{3,}', qlow_expanded))
        # Service nouns from the Second Schedule: if the question names a
        # service, chunks that actually mention that service + a rate win
        # over long sections (e.g. the s.52 penalty table) that merely
        # contain the word "percent".
        SERVICE_NOUNS = {"restaurant", "hotel", "telecom", "construction", "health",
            "hospital", "beauty", "salon", "barber", "gym", "digital", "software",
            "advertisement", "advertising", "courier", "rent", "car", "ride",
            "marketplace", "trading", "laboratory", "lab", "doctor", "lawyer",
            "wedding", "marriage", "catering", "transport", "travel", "agent",
            "insurance", "bank", "banking", "security", "architect", "engineer",
            "consultant", "call", "franchise", "event", "cinema", "parking",
            "valuation", "saloon", "parlour", "parlor"}
        # Service nouns come from the ORIGINAL question only. The query
        # expansion adds words like "restaurant" (RIMS expansion) that
        # must not trigger the schedule service boost, or a restaurant
        # schedule window swamps the real answer (Q14: s.34 invoicing).
        # Match by prefix so "renting" still counts as the "rent" service
        # (Q10 regressed when only exact tokens were used).
        q_orig_tokens = set(re.findall(r'[a-z]{3,}', query.lower()))
        q_services = {n for n in SERVICE_NOUNS
                      if any(t.startswith(n) or n.startswith(t) for t in q_orig_tokens)}
        ranked = []
        for i, s in enumerate(scores):
            c = self.chunks[i]
            if not include_past and c["status"] != "current":
                continue
            if include_past and year:
                ef, et = c["effective_from"], c["effective_to"]
                if ef and int(ef[:4]) > year:
                    continue
                if et and int(et[:4]) < year:
                    continue
            # title boost: a chunk whose section title matches the question
            # is usually the right section, even if its body is long.
            title_tokens = set(re.findall(r'[a-z]{3,}', (c["title"] + " " + c["section_or_schedule_item"]).lower()))
            overlap = len(qtokens & title_tokens) / max(len(qtokens), 1)
            boost = 0.35 * overlap
            if q_services:
                ctext = c["text"].lower()
                # service boost only for schedule / rate chunks: the s.52
                # penalty table also mentions restaurants, but it is not a
                # rate source for the service.
                if any(noun in ctext for noun in q_services):
                    if "Schedule" in c["section_or_schedule_item"] or "s.9" in c["section_or_schedule_item"]:
                        boost += 0.25
                    elif "Appeal" not in c["title"] and "Offence" not in c["title"]:
                        boost += 0.10
            # Withholding questions: the answer lives in sections whose
            # title says so (Act s.14, Regulations s.121). Boost them hard,
            # or the generic "withholding" mentions everywhere else win.
            if "withhold" in qlow:
                if "withhold" in (c["title"] + " " + c["section_or_schedule_item"]).lower():
                    boost += 0.25
                # "Services not subject to withholding" is the exact answer
                # ONLY when the question is whether withholding applies at
                # all ("is withholding applicable", "exempt"). For a
                # "how much do I withhold" question it must not outrank
                # the amount sections (s.5 full withholding, s.6 fifty
                # percent): it lists exemptions, not the amount.
                if ("not subject" in (c["title"] + " " + c["section_or_schedule_item"]).lower()
                        and any(w in qlow for w in ("applicable", "apply", "applies",
                                                    "exempt", "subject to", "whether"))):
                    boost += 0.10
            # Monthly-return questions ("how do I file a return, 15th/18th
            # deadlines") must not top a withholding-statement section:
            # s.11 is statements BY withholding agents, not the monthly
            # return. Demote it unless the question asks about withholding
            # statements specifically.
            if ("return" in qlow
                    and any(w in qlow for w in ("file", "filing", "deadline", "15th", "18th"))
                    and "withholding statement" not in qlow
                    and "withholding statement" in (c["title"] + " " + c["section_or_schedule_item"]).lower()):
                boost -= 0.20
            # Regulations s.121 is withholding ONLY for petroleum transport
            # (one Part of the Regulations). A general withholding question
            # must not top it over the Act's s.14.
            if (c["short"] == "KP-STS-Regulations-2024"
                    and c["section_or_schedule_item"].startswith("s.121")
                    and not any(w in qlow for w in ("petroleum", "transport", "tanker", "oil"))):
                boost -= 0.20
            # Demote penalty/appeal sections for questions that are not
            # about penalties or appeals: the s.52/s.53 penalty table is
            # 19 long parts full of percent figures and otherwise swamps
            # rate questions.
            if not any(w in qlow for w in ("appeal", "penal", "offence", "tribunal", "court", "prosecut")):
                if any(w in c["title"] for w in ("Appeal to the High Court", "Offences and penalties")):
                    boost -= 0.30
            ranked.append((float(s) * PRIORITY_W.get(c["priority"], 0.8) + boost, i))
        ranked.sort(reverse=True)
        # diversity: at most 2 chunks per section in the top-k, so one long
        # section (e.g. s.52, split into 19 parts) cannot fill the whole list.
        out = []
        seen = {}
        for s, i in ranked:
            c = self.chunks[i]
            base = re.sub(r'\s*\(part \d+/\d+\)', '', c["section_or_schedule_item"])
            base = re.sub(r'\s+items \d+-\d+', '', base)
            key = (c["short"], base)
            if seen.get(key, 0) >= 2:
                continue
            seen[key] = seen.get(key, 0) + 1
            cc = dict(c)
            cc["score"] = round(s, 4)
            out.append(cc)
            if len(out) >= k:
                break
        # Rate questions always need the standard-rate definition (s.9,
        # 15%): schedule windows give the reduced rate but never state
        # what "standard rate" means, so Groq otherwise says it is unknown.
        if any(w in qlow for w in ("rate", "percent", "%", "cash", "standard")):
            if not any(c["section_or_schedule_item"].startswith("s.9 ") for c in out):
                for s, i in ranked:
                    c = self.chunks[i]
                    if c["section_or_schedule_item"].startswith("s.9 ") and c["status"] == "current":
                        cc = dict(c)
                        cc["score"] = round(s, 4)
                        out.insert(min(2, len(out)), cc)
                        out = out[:k]
                        break
        return out, {"past_year": year, "include_past": include_past}

    def schedule_chunk_for_row(self, row):
        """The current Second Schedule window a rate-table row's figure
        comes from, so the answer's cited passage is among the sources.
        Schedule windows are ~1200-char slices that can split one serial's
        description across two windows, so match on the row's keyword
        overlap, not an exact phrase. Only current consolidated-Act
        windows count, and only the pp.70-98 printing: the same PDF
        reprints the schedule at pp.99-117 with superseded figures.
        Returns the chunk dict, or None when nothing matches well."""
        if not row:
            return None
        item = str(row.get("item", ""))
        if item == "s.9" or item.startswith("s."):
            return None
        kws = [kw for kw in row.get("keywords", []) if len(kw) >= 3]
        if not kws:
            return None
        best, best_hits = None, 0
        for c in self.chunks:
            if c.get("status") != "current":
                continue
            if c.get("section_or_schedule_item") != "Second Schedule":
                continue
            if "consolidated" not in c.get("document", ""):
                continue
            if c.get("source_page", 0) >= 99:
                continue
            text = (c.get("text") or "").lower()
            hits = sum(1 for kw in kws
                       if re.search(r"\b" + re.escape(kw) + r"\b", text))
            if hits > best_hits:
                best, best_hits = c, hits
        return best if best_hits >= 3 else None

    def rate_conflict(self, results):
        """Flag a real conflict only: different rates for the SAME provision
        (same document + same section/schedule base). Different rates in
        different provisions (e.g. a 5% penalty in s.52 vs a 6% restaurant
        rate in the Second Schedule) are not a conflict, they are different law.
        Returns a short warning string or ''."""
        # Only a single schedule chunk stating two different rates for one
        # item counts as a conflict. A long section (e.g. the Finance Act
        # 2025 amendment that substitutes whole schedules, or the s.52
        # penalty table) legitimately contains many different rates for
        # different services/offences, so grouping rates by section there
        # is a false positive.
        for c in results:
            if c["chunk_kind"] in ("schedule_item",):
                rates = set(c.get("rate_values", []))
                # normalise "05%" vs "5%"
                norm = {r.replace("05%", "5%").replace("05 percent", "5 percent") for r in rates}
                if len(norm) > 1:
                    return ("CONFLICT IN SOURCES: one schedule chunk states "
                            f"different rates ({', '.join(sorted(norm))}) in "
                            f"{c['section_or_schedule_item']}. Do not pick one "
                            "silently - check the effective dates and the exact "
                            "service / condition before answering.")
        return ""

def format_sources(results):
    lines = []
    for i, c in enumerate(results, 1):
        lines.append(f"[{i}] {c['reference']} (p. {c['source_page']}, score {c['score']})")
    return "\n".join(lines)

DISCLAIMER = ("Disclaimer: this is information from KPRA law as in the documents "
              "provided, not legal advice. Confirm with KPRA or a tax adviser, "
              "especially for filing deadlines, penalties and appeals.")
