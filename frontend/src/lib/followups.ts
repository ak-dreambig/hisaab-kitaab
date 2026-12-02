/* Static follow-up suggestions (S8/S9). At most 3 per answer, drawn
 * from a per-topic map, no second LLM call for v1. */

const TOPICS: { match: RegExp; chips: string[] }[] = [
  {
    match: /restaurant|hotel|card|cash|food|dining/i,
    chips: [
      'What is the rate if I pay in cash?',
      'When is the KPRA return due each month?',
      'Which services are exempt from KPRA tax?',
    ],
  },
  {
    match: /penalt|late|return|filing|deadline/i,
    chips: [
      'What is the default surcharge on unpaid tax?',
      'What is the penalty for not registering?',
      'How do I appeal a penalty?',
    ],
  },
  {
    match: /withhold|unregistered|supplier|government/i,
    chips: [
      'Which services are not subject to withholding?',
      'Where do I deposit withheld tax?',
      'What is the standard sales tax rate?',
    ],
  },
  {
    match: /rate|tax|percent|it service|digital/i,
    chips: [
      'What is the standard sales tax rate?',
      'Are educational services exempt?',
      'When is the KPRA return due each month?',
    ],
  },
]

const FALLBACK = [
  'What is the standard sales tax rate?',
  'When is the KPRA return due each month?',
  'Are educational services exempt?',
]

export function followUpsFor(question: string, answer: string): string[] {
  const text = `${question} ${answer}`
  for (const topic of TOPICS) {
    if (topic.match.test(text)) return topic.chips
  }
  return FALLBACK
}

export const STARTER_QUESTIONS = [
  'What is the sales tax on a restaurant bill of Rs 100,000 paid by card?',
  'What is the penalty if I file my monthly return 20 days late?',
  'How much tax is withheld from an unregistered supplier?',
  'What is the sales tax rate for IT services in KP?',
  'When is the KPRA return due each month?',
]
