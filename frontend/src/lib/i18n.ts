/**
 * Interface strings for Hisaab Kitaab (EN / اردو).
 *
 * The law itself, the citations and the deterministic figures stay in
 * English in both modes, the Act, the Regulations and the rate table
 * are English documents, and translating a figure or a section reference
 * would break the citation. Only the interface chrome is translated.
 * Starters are stored as {en, ur} pairs: the Urdu text is shown in Urdu
 * mode, but the English question is what gets sent to the backend, so
 * retrieval still works.
 */
export type Lang = 'en' | 'ur'

export const LANG_KEY = 'hisaab-lang'

export function readLang(): Lang {
  try {
    return window.localStorage.getItem(LANG_KEY) === 'ur' ? 'ur' : 'en'
  } catch {
    return 'en'
  }
}

export type Strings = {
  brandTagline: string
  newChat: string
  searchConversations: string
  calculators: string
  taxCalendar: string
  whatChanged: string
  browseRates: string
  darkMode: string
  lightMode: string
  noConversations: string
  noConversationsMatch: string
  loadingConversations: string
  emptyHeading: string
  emptySub: string
  emptyDisclaimer: string
  browseRatesLink: string
  tip: string
  composerPlaceholder: string
  composerHint: string
  sendQuestion: string
  stopGenerating: string
  lawLoaded: string
  backendUnreachable: string
  backendUnreachableNote: string
  answersEnglishNote: string
  copy: string
  copied: string
  regenerate: string
  sources: string
  couldNotFindTitle: string
  couldNotFindBody: string
  jumpToLatest: string
  loadingConversation: string
  skipToContent: string
  openMenu: string
  closeSidebar: string
  expandSidebar: string
  collapseSidebar: string
  switchToLight: string
  switchToDark: string
  language: string
  today: string
  prev7Days: string
  older: string
  save: string
  renameWord: string
  deleteWord: string
  deleteConfirm: string
  retry: string
}

const EN: Strings = {
  brandTagline: 'Khyber Pakhtunkhwa sales tax on services',
  newChat: 'New chat',
  searchConversations: 'Search conversations…',
  calculators: 'Calculators',
  taxCalendar: 'Tax calendar',
  whatChanged: 'What changed in 2026',
  browseRates: 'Browse the rate table',
  darkMode: 'Dark mode',
  lightMode: 'Light mode',
  noConversations: 'No conversations yet. Ask a question to start one.',
  noConversationsMatch: 'No conversations match your search.',
  loadingConversations: 'Loading conversations…',
  emptyHeading: 'Ask about KPRA sales tax on services',
  emptySub:
    'Rates, registration, deadlines, exemptions and withholding, answered from the KP Sales Tax on Services Act 2022, the Regulations and the Finance Acts, with the exact passage cited for every claim.',
  emptyDisclaimer:
    'This is information from KPRA law, not legal advice. Verify against the Act and notifications linked under each answer.',
  browseRatesLink: 'Or browse the full rate table',
  tip: 'Tip: click any citation number like [1] to see the exact passage it came from.',
  composerPlaceholder: 'Ask about KPRA tax: rates, deadlines, exemptions…',
  composerHint:
    'Answers cite KPRA law. Figures are calculated from the rate table, not generated. Enter sends, Shift+Enter adds a line.',
  sendQuestion: 'Send question',
  stopGenerating: 'Stop generating',
  lawLoaded: 'KPRA law loaded',
  backendUnreachable: 'Backend unreachable',
  backendUnreachableNote: 'The backend at 127.0.0.1:8000 is not answering. Start it and refresh.',
  answersEnglishNote: '',
  copy: 'Copy',
  copied: 'Copied',
  regenerate: 'Regenerate',
  sources: 'Sources',
  couldNotFindTitle: 'I couldn’t find this in the KPRA sources searched',
  couldNotFindBody:
    'I searched the KP Sales Tax on Services Act 2022 (as updated to Finance Act 2026), the KPRA Regulations 2024, the Withholding Regulation 2024 and the Finance Acts, and found nothing relevant to “{q}”. That means the documents don’t cover it as asked, not that the rule doesn’t exist. Try rephrasing, or ask a narrower question.',
  jumpToLatest: 'Jump to latest',
  loadingConversation: 'Loading conversation…',
  skipToContent: 'Skip to main content',
  openMenu: 'Open menu',
  closeSidebar: 'Close sidebar',
  expandSidebar: 'Expand sidebar',
  collapseSidebar: 'Collapse sidebar',
  switchToLight: 'Switch to light mode',
  switchToDark: 'Switch to dark mode',
  language: 'Language',
  today: 'Today',
  prev7Days: 'Previous 7 days',
  older: 'Older',
  save: 'Save',
  renameWord: 'Rename',
  deleteWord: 'Delete',
  deleteConfirm: 'Delete?',
  retry: 'Retry',
}

const UR: Strings = {
  brandTagline: 'خیبر پختونخوا سیلز ٹیکس آن سروسز',
  newChat: 'نئی چیٹ',
  searchConversations: 'گفتگو تلاش کریں…',
  calculators: 'کیلکولیٹر',
  taxCalendar: 'ٹیکس کیلنڈر',
  whatChanged: '2026 میں کیا بدلا',
  browseRates: 'ریٹ ٹیبل دیکھیں',
  darkMode: 'ڈارک موڈ',
  lightMode: 'لائٹ موڈ',
  noConversations: 'ابھی کوئی گفتگو نہیں۔ سوال پوچھ کر شروع کریں۔',
  noConversationsMatch: 'آپ کی تلاش سے کوئی گفتگو نہیں ملی۔',
  loadingConversations: 'گفتگو لوڈ ہو رہی ہے…',
  emptyHeading: 'کے پی آر اے سیلز ٹیکس کے بارے میں پوچھیں',
  emptySub:
    'ریٹ، رجسٹریشن، آخری تاریخیں، چھوٹ اور ودہولڈنگ، کے پی سیلز ٹیکس آن سروسز ایکٹ 2022، ریگولیشنز اور فنانس ایکٹس سے جواب، ہر دعوے کے ساتھ اصل عبارت کا حوالہ۔',
  emptyDisclaimer:
    'یہ کے پی آر اے قانون سے معلومات ہیں، قانونی مشورہ نہیں۔ ہر جواب کے نیچے دیے گئے ایکٹ اور نوٹیفکیشن سے تصدیق کریں۔',
  browseRatesLink: 'یا مکمل ریٹ ٹیبل دیکھیں',
  tip: 'اشارہ: کسی بھی حوالہ نمبر جیسے [1] پر کلک کریں تو اصل عبارت دیکھیں گے۔',
  composerPlaceholder: 'کے پی آر اے ٹیکس کے بارے میں پوچھیں، ریٹ، آخری تاریخیں، چھوٹ…',
  composerHint:
    'جوابات میں کے پی آر اے قانون کا حوالہ ہوتا ہے۔ اعداد ریٹ ٹیبل سے حساب کیے جاتے ہیں، بنائے نہیں جاتے۔ انٹر بھیجتا ہے، شفٹ+انٹر نئی لائن۔',
  sendQuestion: 'سوال بھیجیں',
  stopGenerating: 'بند کریں',
  lawLoaded: 'قانون دستیاب ہے',
  backendUnreachable: 'بیک اینڈ دستیاب نہیں',
  backendUnreachableNote: '127.0.0.1:8000 پر بیک اینڈ جواب نہیں دے رہا۔ اسے شروع کریں اور صفحہ تازہ کریں۔',
  answersEnglishNote:
    'جوابات انگریزی میں ہیں کیونکہ قانون، حوالے اور اعداد انگریزی دستاویزات سے ہیں۔',
  copy: 'کاپی',
  copied: 'کاپی ہو گیا',
  regenerate: 'دوبارہ بنائیں',
  sources: 'ذرائع',
  couldNotFindTitle: 'تلاش کی گئی کے پی آر اے دستاویزات میں یہ نہیں ملا',
  couldNotFindBody:
    'میں نے کے پی سیلز ٹیکس آن سروسز ایکٹ 2022 (فنانس ایکٹ 2026 تک اپ ڈیٹ شدہ)، کے پی آر اے ریگولیشنز 2024، ودہولڈنگ ریگولیشن 2024 اور فنانس ایکٹس تلاش کیے، اور “{q}” سے متعلق کچھ نہیں ملا۔ اس کا مطلب یہ ہے کہ دستاویزات میں یہ بات اس طرح نہیں ہے، یہ نہیں کہ قاعدہ موجود نہیں۔ دوبارہ لکھ کر پوچھیں، یا سوال چھوٹا کریں۔',
  jumpToLatest: 'تازہ ترین پر جائیں',
  loadingConversation: 'گفتگو لوڈ ہو رہی ہے…',
  skipToContent: 'مرکزی مواد پر جائیں',
  openMenu: 'مینیو کھولیں',
  closeSidebar: 'سائیڈبار بند کریں',
  expandSidebar: 'سائیڈبار کھولیں',
  collapseSidebar: 'سائیڈبار سمیٹیں',
  switchToLight: 'لائٹ موڈ پر جائیں',
  switchToDark: 'ڈارک موڈ پر جائیں',
  language: 'زبان',
  today: 'آج',
  prev7Days: 'پچھلے 7 دن',
  older: 'پرانا',
  save: 'محفوظ کریں',
  renameWord: 'نام بدلیں',
  deleteWord: 'حذف کریں',
  deleteConfirm: 'حذف کریں؟',
  retry: 'دوبارہ کوشش کریں',
}

export const STRINGS: Record<Lang, Strings> = { en: EN, ur: UR }

/** Starter questions: Urdu text is shown in Urdu mode, but the English
 * question is what is sent to the backend so retrieval still works. */
export const STARTERS: { en: string; ur: string }[] = [
  {
    en: 'What is the sales tax on a restaurant bill of Rs 100,000 paid by card?',
    ur: 'کارڈ سے ادا کیے گئے 100,000 روپے کے ریسٹورنٹ بل پر سیلز ٹیکس کتنا ہے؟',
  },
  {
    en: 'What is the penalty if I file my monthly return 20 days late?',
    ur: 'اگر ماہانہ گوشوارہ 20 دن تاخیر سے جمع کراؤں تو جرمانہ کتنا ہوگا؟',
  },
  {
    en: 'How much tax is withheld from an unregistered supplier?',
    ur: 'غیر رجسٹرڈ سپلائر سے کتنا ٹیکس کاٹا جاتا ہے؟',
  },
  {
    en: 'What is the sales tax rate for IT services in KP?',
    ur: 'کے پی میں آئی ٹی خدمات پر سیلز ٹیکس کی شرح کیا ہے؟',
  },
  {
    en: 'When is the KPRA return due each month?',
    ur: 'ہر ماہ کے پی آر اے گوشوارہ کب جمع کرانا ہوتا ہے؟',
  },
]

export type CalcStrings = {
  title: string
  subtitle: string
  note: string
  restaurant: string
  withholding: string
  lateReturn: string
  lateDeposit: string
  surcharge: string
  amount: string
  paymentMode: string
  card: string
  cash: string
  corporate: string
  service: string
  calculate: string
  calculating: string
  daysLate: string
  taxPayable: string
  taxDue: string
  monthsLate: string
  fraud: string
  firstMiscalculation: string
  firstMiscalculationHint: string
  fraudHint: string
  monthsHint: string
  withholdingCase: string
  caseGeneral: string
  caseAdvertisement: string
  caseUnregistered: string
  caseGovernment: string
  caseReducedRate: string
  caseExempt: string
  exemptService: string
  telecom: string
  banking: string
  courier: string
  errorPrefix: string
  restaurantServiceLabel: string
}

const CALC_EN: CalcStrings = {
  title: 'Calculators',
  subtitle:
    'Figures calculated straight from the KPRA rate table and the Act, no chat, no guessing. Every result shows its formula and its source.',
  note: 'Calculated, not AI-generated. Check the citation on each result.',
  restaurant: 'Restaurant bill',
  withholding: 'Withholding',
  lateReturn: 'Late return penalty',
  lateDeposit: 'Late deposit penalty',
  surcharge: 'Default surcharge',
  amount: 'Amount (Rs)',
  paymentMode: 'Payment mode',
  card: 'Card / digital',
  cash: 'Cash',
  corporate: 'Corporate customer',
  service: 'Service',
  calculate: 'Calculate',
  calculating: 'Calculating…',
  daysLate: 'Days late',
  taxPayable: 'Tax payable (Rs)',
  taxDue: 'Tax due (Rs)',
  monthsLate: 'Months late',
  fraud: 'Tax fraud involved',
  firstMiscalculation: 'First miscalculation this financial year',
  firstMiscalculationHint: 'The first miscalculation in a financial year carries no penalty (s.53 serial 10).',
  fraudHint: 'Fraud is charged at 36% per annum instead of 24% (s.54).',
  monthsHint: 'A part of a month counts as a full month.',
  withholdingCase: 'Case',
  caseGeneral: 'General: 50%',
  caseAdvertisement: 'Advertisement: 100%',
  caseUnregistered: 'Unregistered / inactive supplier: 100%',
  caseGovernment: 'Services to government: 100%',
  caseReducedRate: 'Reduced-rate service: 100%',
  caseExempt: 'Exempt: 0% (telecom, banking, courier)',
  exemptService: 'Exempt service',
  telecom: 'Telecom',
  banking: 'Banking',
  courier: 'Courier',
  errorPrefix: 'Could not calculate: ',
  restaurantServiceLabel: 'Restaurant and hotel services',
}

const CALC_UR: CalcStrings = {
  title: 'کیلکولیٹر',
  subtitle:
    'اعداد براہ راست کے پی آر اے ریٹ ٹیبل اور ایکٹ سے حساب کیے جاتے ہیں، نہ چیٹ، نہ اندازہ۔ ہر نتیجے کے ساتھ فارمولا اور حوالہ دیا جاتا ہے۔',
  note: 'حساب شدہ، اے آئی سے بنایا ہوا نہیں۔ ہر نتیجے پر حوالہ دیکھیں۔',
  restaurant: 'ریسٹورنٹ بل',
  withholding: 'ودہولڈنگ',
  lateReturn: 'تاخیر سے گوشوارے کا جرمانہ',
  lateDeposit: 'تاخیر سے جمع کرانے کا جرمانہ',
  surcharge: 'ڈیفالٹ سرچارج',
  amount: 'رقم (روپے)',
  paymentMode: 'ادائیگی کا طریقہ',
  card: 'کارڈ / ڈیجیٹل',
  cash: 'نقد',
  corporate: 'کارپوریٹ گاہک',
  service: 'خدمت',
  calculate: 'حساب کریں',
  calculating: 'حساب ہو رہا ہے…',
  daysLate: 'تاخیر کے دن',
  taxPayable: 'قابل ادا ٹیکس (روپے)',
  taxDue: 'واجب الادا ٹیکس (روپے)',
  monthsLate: 'تاخیر کے مہینے',
  fraud: 'ٹیکس فراڈ شامل ہے',
  firstMiscalculation: 'اس مالی سال میں پہلی غلطی',
  firstMiscalculationHint: 'مالی سال کی پہلی غلطی پر کوئی جرمانہ نہیں (دفعہ 53، نمبر 10)۔',
  fraudHint: 'فراڈ پر 24 فیصد کے بجائے 36 فیصد سالانہ لیا جاتا ہے (دفعہ 54)۔',
  monthsHint: 'مہینے کا کچھ حصہ بھی پورا مہینہ گنا جاتا ہے۔',
  withholdingCase: 'صورت',
  caseGeneral: 'عام: 50 فیصد',
  caseAdvertisement: 'اشتہار: 100 فیصد',
  caseUnregistered: 'غیر رجسٹرڈ / غیر فعال سپلائر: 100 فیصد',
  caseGovernment: 'حکومت کو خدمات: 100 فیصد',
  caseReducedRate: 'کم شرح والی خدمت: 100 فیصد',
  caseExempt: 'مستثنیٰ: 0 فیصد (ٹیلی کام، بینکنگ، کوریئر)',
  exemptService: 'مستثنیٰ خدمت',
  telecom: 'ٹیلی کام',
  banking: 'بینکنگ',
  courier: 'کوریئر',
  errorPrefix: 'حساب نہیں ہو سکا: ',
  restaurantServiceLabel: 'ریسٹورنٹ اور ہوٹل خدمات',
}

export const CALC_STRINGS: Record<Lang, CalcStrings> = { en: CALC_EN, ur: CALC_UR }

export type CalendarStrings = {
  title: string
  subtitle: string
  payTax: string
  fileReturn: string
  daysLeft: string
  dueToday: string
  overdueBy: string
  period: string
  upcomingCycles: string
  payBy: string
  fileBy: string
  julyNote: string
  periodNote: string
}

const CAL_EN: CalendarStrings = {
  title: 'Tax calendar',
  subtitle:
    'The monthly KPRA cycle. The tax period is a calendar month: pay the tax by the 15th and file the return by the 18th of the following month.',
  payTax: 'Pay the tax',
  fileReturn: 'File the return',
  daysLeft: 'days left',
  dueToday: 'due today',
  overdueBy: 'days overdue',
  period: 'Tax period',
  upcomingCycles: 'Upcoming cycles',
  payBy: 'Pay by',
  fileBy: 'File by',
  julyNote:
    'Rates change every July. Each year’s Finance Act takes effect on 1 July. Check the rate table again after 1 July before relying on a rate.',
  periodNote: 'Deadlines are for the tax period shown. A return filed late draws the s.53 penalty; unpaid tax draws default surcharge under s.54.',
}

const CAL_UR: CalendarStrings = {
  title: 'ٹیکس کیلنڈر',
  subtitle:
    'ماہانہ کے پی آر اے چکر۔ ٹیکس کی مدت ایک کیلنڈر مہینہ ہے: اگلے مہینے کی 15 تاریخ تک ٹیکس ادا کریں اور 18 تاریخ تک گوشوارہ جمع کرائیں۔',
  payTax: 'ٹیکس ادا کریں',
  fileReturn: 'گوشوارہ جمع کرائیں',
  daysLeft: 'دن باقی',
  dueToday: 'آج آخری تاریخ ہے',
  overdueBy: 'دن گزر چکے',
  period: 'ٹیکس کی مدت',
  upcomingCycles: 'آنے والے چکر',
  payBy: 'ادائیگی کی آخری تاریخ',
  fileBy: 'گوشوارہ جمع کرانے کی آخری تاریخ',
  julyNote:
    'ریٹ ہر جولائی میں بدلتے ہیں۔ ہر سال کا فنانس ایکٹ یکم جولائی سے نافذ ہوتا ہے۔ یکم جولائی کے بعد کسی ریٹ پر بھروسہ کرنے سے پہلے ریٹ ٹیبل دوبارہ دیکھیں۔',
  periodNote: 'آخری تاریخیں بتائی گئی ٹیکس مدت کے لیے ہیں۔ تاخیر سے گوشوارے پر دفعہ 53 کا جرمانہ، اور ادا نہ کیے گئے ٹیکس پر دفعہ 54 کا ڈیفالٹ سرچارج لگتا ہے۔',
}

export const CALENDAR_STRINGS: Record<Lang, CalendarStrings> = { en: CAL_EN, ur: CAL_UR }

export type ChangeItem = { title: string; body: string; source: string }

export type ChangesStrings = {
  title: string
  subtitle: string
  effective: string
}

const CHANGES_EN: ChangesStrings = {
  title: 'What changed in Finance Act 2026',
  subtitle:
    'The Finance Act 2026 (assented 1 July 2026) changed KP sales tax on services. Everything below is verified against the Act and the Second Schedule, nothing here is guessed.',
  effective: 'In force 1 July 2026',
}

const CHANGES_UR: ChangesStrings = {
  title: 'فنانس ایکٹ 2026 میں کیا بدلا',
  subtitle:
    'فنانس ایکٹ 2026 (یکم جولائی 2026 سے نافذ) نے کے پی سیلز ٹیکس آن سروسز میں تبدیلیاں کیں۔ نیچے ہر بات ایکٹ اور سیکنڈ شیڈول سے تصدیق شدہ ہے، کچھ بھی اندازے سے نہیں لکھا گیا۔',
  effective: 'یکم جولائی 2026 سے نافذ',
}

export const CHANGES_STRINGS: Record<Lang, ChangesStrings> = { en: CHANGES_EN, ur: CHANGES_UR }

/** Verified Finance Act 2026 changes only (RAG-PLAN.md + rate_table_verify.md). */
export const CHANGES: { en: ChangeItem; ur: ChangeItem }[] = [
  {
    en: {
      title: 'Standard rate stays 15%',
      body: 'The standard rate under s.9 is still 15%. Telecom stays at 19.5%. The Finance Act 2026 did not change the headline rates, the changes are in the schedule items and the penalty table.',
      source: 'KP Sales Tax on Services Act 2022, s.9 and Second Schedule serial 1',
    },
    ur: {
      title: 'معیاری شرح 15 فیصد ہی رہی',
      body: 'دفعہ 9 کے تحت معیاری شرح اب بھی 15 فیصد ہے۔ ٹیلی کام 19.5 فیصد پر برقرار ہے۔ فنانس ایکٹ 2026 نے بنیادی شرحیں نہیں بدلیں، تبدیلیاں شیڈول اور جرمانوں کی جدول میں ہیں۔',
      source: 'کے پی سیلز ٹیکس آن سروسز ایکٹ 2022، دفعہ 9 اور سیکنڈ شیڈول نمبر 1',
    },
  },
  {
    en: {
      title: 'Restaurants: card 6%, cash is the standard rate',
      body: 'Restaurants, hotels and clubs pay 6% where payment is received digitally (card, wallet or QR). Cash payment is charged at the standard rate of 15%.',
      source: 'Second Schedule serial 2(ii)/(iii), as amended by Gazette Notification 13 May 2026',
    },
    ur: {
      title: 'ریسٹورنٹ: کارڈ 6 فیصد، نقد معیاری شرح',
      body: 'ریسٹورنٹ، ہوٹل اور کلب ڈیجیٹل ادائیگی (کارڈ، والیٹ یا کیو آر) پر 6 فیصد دیتے ہیں۔ نقد ادائیگی پر معیاری شرح 15 فیصد لگتی ہے۔',
      source: 'سیکنڈ شیڈول نمبر 2(ii)/(iii)، گزٹ نوٹیفکیشن 13 مئی 2026 کے مطابق',
    },
  },
  {
    en: {
      title: 'New serial 44: ADP-funded projects',
      body: 'Serial 44 was substituted: construction and other services on ADP-funded projects approved after 1 July 2025 are charged 4%. Ongoing projects approved between 1 July 2021 and 30 June 2025 pay 2%. Social welfare projects are exempt.',
      source: 'Second Schedule serial 44, substituted by Finance Act 2026',
    },
    ur: {
      title: 'نیا نمبر 44: اے ڈی پی منصوبے',
      body: 'نمبر 44 بدل دیا گیا: یکم جولائی 2025 کے بعد منظور شدہ اے ڈی پی منصوبوں پر تعمیرات اور دیگر خدمات پر 4 فیصد لگتا ہے۔ یکم جولائی 2021 سے 30 جون 2025 کے درمیان منظور شدہ جاری منصوبوں پر 2 فیصد۔ سماجی بہبود کے منصوبے مستثنیٰ ہیں۔',
      source: 'سیکنڈ شیڈول نمبر 44، فنانس ایکٹ 2026 کے ذریعے تبدیل شدہ',
    },
  },
  {
    en: {
      title: 'New serial 45: online trading platforms, 5%',
      body: 'Services through digital or online platforms that enable trading in virtual assets, digital assets, financial instruments and other tradable instruments are now taxed at 5%, with no input tax adjustment.',
      source: 'Second Schedule serial 45, inserted by Finance Act 2026',
    },
    ur: {
      title: 'نیا نمبر 45: آن لائن ٹریڈنگ پلیٹ فارم، 5 فیصد',
      body: 'ڈیجیٹل یا آن لائن پلیٹ فارم کے ذریعے ورچوئل اثاثوں، ڈیجیٹل اثاثوں، مالی آلات اور دیگر قابل تجارت چیزوں کی خرید و فروخت کی خدمات پر اب 5 فیصد ٹیکس ہے، بغیر ان پٹ ٹیکس ایڈجسٹمنٹ کے۔',
      source: 'سیکنڈ شیڈول نمبر 45، فنانس ایکٹ 2026 کے ذریعے شامل شدہ',
    },
  },
  {
    en: {
      title: 'Penalty table replaced (s.53)',
      body: 'The whole s.53 penalty table was substituted. A late return now draws Rs 10,000 per tax period (it was Rs 9,000), or Rs 300 per day if the return is filed within 10 days of the due date. Failing to register draws Rs 200,000 or 5% of the tax, whichever is higher.',
      source: 'KP Sales Tax on Services Act 2022, s.53, penalty table substituted by Finance Act 2026',
    },
    ur: {
      title: 'جرمانوں کی جدول بدل دی گئی (دفعہ 53)',
      body: 'دفعہ 53 کی پوری جرمانوں کی جدول بدل دی گئی۔ تاخیر سے گوشوارے پر اب 10,000 روپے فی ٹیکس مدت جرمانہ ہے (پہلے 9,000 روپے تھا)، یا اگر گوشوارہ آخری تاریخ کے 10 دن کے اندر جمع کرایا جائے تو 300 روپے فی دن۔ رجسٹر نہ کرانے پر 200,000 روپے یا ٹیکس کا 5 فیصد، جو زیادہ ہو۔',
      source: 'کے پی سیلز ٹیکس آن سروسز ایکٹ 2022، دفعہ 53، فنانس ایکٹ 2026 کے ذریعے تبدیل شدہ',
    },
  },
  {
    en: {
      title: 'E-invoicing widened (new s.34A)',
      body: 'The Restaurant Invoice Management System (RIMS) rule for restaurants and hotels is joined by a new s.34A, which lets the Authority require e-invoicing or a prescribed computerised system for any specified service. Failing to integrate draws a penalty of Rs 500,000 or 5% of the tax involved per instance.',
      source: 'KP Sales Tax on Services Act 2022, s.34A and s.53, Finance Act 2026',
    },
    ur: {
      title: 'ای انوائسنگ کا دائرہ بڑھا دیا گیا (نئی دفعہ 34A)',
      body: 'ریسٹورنٹ اور ہوٹلوں کے لیے ریسٹورنٹ انوائس مینجمنٹ سسٹم (RIMS) کے ساتھ نئی دفعہ 34A شامل کی گئی، جس کے تحت اتھارٹی کسی بھی مخصوص خدمت کے لیے ای انوائسنگ یا مقررہ کمپیوٹرائزڈ سسٹم لازمی کر سکتی ہے۔ سسٹم نہ لگانے پر 500,000 روپے یا شامل ٹیکس کا 5 فیصد فی واقعہ جرمانہ ہے۔',
      source: 'کے پی سیلز ٹیکس آن سروسز ایکٹ 2022، دفعہ 34A اور دفعہ 53، فنانس ایکٹ 2026',
    },
  },
  {
    en: {
      title: 'Big assessments go straight to the Tribunal (new s.70A)',
      body: 'Where the tax demand is over Rs 5 million, the appeal goes directly to the Appellate Tribunal instead of the Collector (Appeals). The Collector (Appeals) deadline stays 30 days; the Tribunal deadline is 60 days.',
      source: 'KP Sales Tax on Services Act 2022, s.70A, Finance Act 2025',
    },
    ur: {
      title: 'بڑے مطالبات سیدھے ٹریبونل جائیں گے (نئی دفعہ 70A)',
      body: 'جہاں ٹیکس کا مطالبہ 5 ملین روپے سے زیادہ ہو، اپیل کلیکٹر (اپیلز) کے بجائے سیدھی اپیلیٹ ٹریبونل میں جائے گی۔ کلیکٹر (اپیلز) کی آخری تاریخ 30 دن برقرار ہے؛ ٹریبونل کی 60 دن ہے۔',
      source: 'کے پی سیلز ٹیکس آن سروسز ایکٹ 2022، دفعہ 70A، فنانس ایکٹ 2025',
    },
  },
]

/** Follow-up chips: same pairing as starters, Urdu shown, English sent. */
export const FOLLOW_UP_UR: Record<string, string> = {
  'What is the rate if I pay in cash?': 'نقد ادائیگی پر شرح کیا ہے؟',
  'When is the KPRA return due each month?': 'ہر ماہ کے پی آر اے گوشوارہ کب جمع کرانا ہوتا ہے؟',
  'Which services are exempt from KPRA tax?': 'کون سی خدمات کے پی آر اے ٹیکس سے مستثنیٰ ہیں؟',
  'What is the default surcharge on unpaid tax?': 'ادا نہ کیے گئے ٹیکس پر ڈیفالٹ سرچارج کتنا ہے؟',
  'What is the penalty for not registering?': 'رجسٹر نہ کرانے پر جرمانہ کیا ہے؟',
  'How do I appeal a penalty?': 'جرمانے کے خلاف اپیل کیسے کریں؟',
  'Which services are not subject to withholding?': 'کون سی خدمات ودہولڈنگ کے تابع نہیں؟',
  'Where do I deposit withheld tax?': 'کاٹا ہوا ٹیکس کہاں جمع کراؤں؟',
  'What is the standard sales tax rate?': 'معیاری سیلز ٹیکس کی شرح کیا ہے؟',
  'Are educational services exempt?': 'کیا تعلیمی خدمات مستثنیٰ ہیں؟',
}
