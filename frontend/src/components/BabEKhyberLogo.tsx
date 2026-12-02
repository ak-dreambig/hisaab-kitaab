/**
 * Bab-e-Khyber gate monogram, an original clean redraw inspired by the
 * Bab-e-Khyber reference photo (two crenellated towers, an arched bridge,
 * a small Pakistani flag on top). It is NOT the reference file itself
 * (that file is a watermarked stock preview) and it is NOT KPRA's official
 * logo. The silhouette uses currentColor so it stays visible in both
 * themes; the gold roundels and the green flag are fixed accents.
 */
export function BabEKhyberLogo({
  size = 40,
  className,
  title = 'Bab-e-Khyber gate',
}: {
  size?: number
  className?: string
  title?: string
}) {
  return (
    <svg
      width={size}
      height={(size * 124) / 200}
      viewBox="0 0 200 124"
      role="img"
      aria-label={title}
      className={className}
    >
      {/* Towers */}
      <rect x="18" y="34" width="50" height="78" fill="currentColor" />
      <rect x="132" y="34" width="50" height="78" fill="currentColor" />
      {/* Tower crenellations */}
      <g fill="currentColor">
        <rect x="20" y="26" width="8" height="8" />
        <rect x="32" y="26" width="8" height="8" />
        <rect x="44" y="26" width="8" height="8" />
        <rect x="56" y="26" width="8" height="8" />
        <rect x="134" y="26" width="8" height="8" />
        <rect x="146" y="26" width="8" height="8" />
        <rect x="158" y="26" width="8" height="8" />
        <rect x="170" y="26" width="8" height="8" />
      </g>
      {/* Arched bridge between the towers */}
      <path d="M68,52 V34 H132 V52 Q100,30 68,52 Z" fill="currentColor" />
      {/* Bridge crenellations (centre kept clear for the flag pole) */}
      <g fill="currentColor">
        <rect x="74" y="27" width="10" height="7" />
        <rect x="86" y="27" width="10" height="7" />
        <rect x="104" y="27" width="10" height="7" />
        <rect x="116" y="27" width="10" height="7" />
      </g>
      {/* Gold roundels on the bridge, like the reference */}
      <circle cx="80" cy="41" r="3" fill="#B45309" />
      <circle cx="120" cy="41" r="3" fill="#B45309" />
      {/* Arched doorways */}
      <path d="M37,112 V90 A6,6 0 0 1 49,90 V112 Z" fill="#0B1B33" />
      <path d="M151,112 V90 A6,6 0 0 1 163,90 V112 Z" fill="#0B1B33" />
      {/* Tower window slits */}
      <g fill="#0B1B33">
        <rect x="28" y="62" width="3.5" height="9" />
        <rect x="56" y="62" width="3.5" height="9" />
        <rect x="142" y="62" width="3.5" height="9" />
        <rect x="170" y="62" width="3.5" height="9" />
      </g>
      {/* Stone plinths and ground line */}
      <rect x="12" y="112" width="62" height="6" fill="#2A3B4E" />
      <rect x="126" y="112" width="62" height="6" fill="#2A3B4E" />
      <rect x="12" y="118" width="176" height="2" fill="#C4A35A" />
      {/* Flag pole and Pakistani flag */}
      <rect x="99" y="10" width="2" height="24" fill="currentColor" />
      <rect x="101" y="10" width="20" height="11" fill="#046A38" />
      <circle cx="109" cy="15.5" r="3.2" fill="#FFFFFF" />
      <circle cx="110.5" cy="15.5" r="2.7" fill="#046A38" />
      <path
        d="M115.5,12.2 L116.2,14.2 L118.2,14.9 L116.2,15.6 L115.5,17.6 L114.8,15.6 L112.8,14.9 L114.8,14.2 Z"
        fill="#FFFFFF"
      />
    </svg>
  )
}
