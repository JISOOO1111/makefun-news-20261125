#!/usr/bin/env python3
"""Render the 1024x1024 illustrated world-news broadsheet for 25 November 2026."""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
import subprocess
import sys
from PIL import Image

CHROME_BIN = "/usr/bin/google-chrome"
REPO_DIR = Path(__file__).resolve().parent
ENTRY_PNG = REPO_DIR / "entry.png"
TMP_HTML = Path("/tmp/ni25_sheet.html")
TMP_RAW_PNG = Path("/tmp/ni25_raw_1024.png")
TMP_TALL_PNG = Path("/tmp/ni25_check_tall.png")


SVG_TRADE = '''
<svg viewBox="0 0 460 158" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Trade tariffs on 14 nations, Fed inflation at 3.8%, and Huawei 10 of 12 verdict">
  <defs>
    <linearGradient id="sky1" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ECE3D2"/>
      <stop offset="100%" stop-color="#FAF5EC"/>
    </linearGradient>
    <linearGradient id="sea1" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1E3A5F"/>
      <stop offset="100%" stop-color="#11223A"/>
    </linearGradient>
  </defs>
  <rect width="460" height="158" fill="url(#sky1)"/>
  <g stroke="#D8CCB6" stroke-width="1">
    <line x1="254" y1="8" x2="254" y2="150"/>
    <line x1="368" y1="8" x2="368" y2="150"/>
  </g>

  <!-- LEFT SCENE: Container ship + bold Tariff stamp -->
  <rect x="0" y="118" width="250" height="40" fill="url(#sea1)"/>
  <!-- Warm sun disc & horizon lines -->
  <circle cx="36" cy="34" r="18" fill="#E9C46A" opacity="0.6"/>
  <line x1="0" y1="118" x2="250" y2="118" stroke="#93C5FD" stroke-width="1" opacity="0.5"/>
  <!-- Crane silhouette in distant port -->
  <g stroke="#94A3B8" stroke-width="1.5" opacity="0.45">
    <line x1="198" y1="118" x2="198" y2="48"/>
    <line x1="180" y1="56" x2="238" y2="44"/>
    <line x1="198" y1="48" x2="230" y2="45"/>
  </g>
  <!-- Ship superstructure / bridge -->
  <rect x="20" y="62" width="26" height="46" fill="#131A26"/>
  <rect x="24" y="67" width="18" height="7" fill="#FAF6EE"/>
  <rect x="24" y="78" width="18" height="5" fill="#94A3B8"/>
  <rect x="29" y="46" width="9" height="16" fill="#B91C1C"/>
  <rect x="29" y="50" width="9" height="3.5" fill="#131A26"/>
  <!-- Stacked Shipping Containers -->
  <g stroke="#131A26" stroke-width="1.2">
    <rect x="50" y="92" width="38" height="16" fill="#B91C1C"/>
    <rect x="90" y="92" width="38" height="16" fill="#1D4ED8"/>
    <rect x="130" y="92" width="38" height="16" fill="#0F766E"/>
    <rect x="170" y="92" width="38" height="16" fill="#D97706"/>
    <rect x="58" y="75" width="36" height="16" fill="#D97706"/>
    <rect x="96" y="75" width="38" height="16" fill="#B91C1C"/>
    <rect x="136" y="75" width="38" height="16" fill="#334155"/>
    <rect x="176" y="75" width="32" height="16" fill="#1D4ED8"/>
    <rect x="82" y="58" width="38" height="16" fill="#0F766E"/>
    <rect x="122" y="58" width="38" height="16" fill="#B91C1C"/>
    <rect x="162" y="58" width="32" height="16" fill="#E09F3E"/>
  </g>
  <!-- Corrugation ribs -->
  <g stroke="#FAF6EE" stroke-width="0.8" opacity="0.42">
    <line x1="62" y1="94" x2="62" y2="106"/><line x1="76" y1="94" x2="76" y2="106"/>
    <line x1="102" y1="94" x2="102" y2="106"/><line x1="116" y1="94" x2="116" y2="106"/>
    <line x1="142" y1="94" x2="142" y2="106"/><line x1="156" y1="94" x2="156" y2="106"/>
    <line x1="108" y1="77" x2="108" y2="89"/><line x1="148" y1="77" x2="148" y2="89"/>
    <line x1="134" y1="60" x2="134" y2="72"/><line x1="148" y1="60" x2="148" y2="72"/>
  </g>
  <!-- Hull -->
  <polygon points="10,108 238,108 223,131 19,131" fill="#131A26"/>
  <polygon points="16,125 227,125 222,132 20,132" fill="#B91C1C"/>
  <!-- Ocean wave arcs -->
  <path d="M0,139 Q18,133 36,139 T72,139 T108,139 T144,139 T180,139 T216,139 T250,139" fill="none" stroke="#60A5FA" stroke-width="1.7" opacity="0.65"/>
  <path d="M0,148 Q18,142 36,148 T72,148 T108,148 T144,148 T180,148 T216,148 T250,148" fill="none" stroke="#93C5FD" stroke-width="1.2" opacity="0.45"/>
  <!-- Bold Tariff Stamp -->
  <g transform="translate(88,12) rotate(-3.5)">
    <rect x="0" y="0" width="148" height="34" rx="3.5" fill="#FEF2F2" stroke="#B91C1C" stroke-width="2.4"/>
    <rect x="3.5" y="3.5" width="141" height="27" rx="1.5" fill="none" stroke="#B91C1C" stroke-width="0.9" stroke-dasharray="3.5,2"/>
    <text x="74" y="22.5" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="14" font-weight="800" fill="#B91C1C" letter-spacing="0.9">14 NATIONS</text>
  </g>

  <!-- CENTER: Fed Inflation Gauge 3.8% -->
  <rect x="262" y="10" width="98" height="138" rx="4" fill="#131A26"/>
  <text x="311" y="29" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="9.5" font-weight="800" fill="#E2E8F0" letter-spacing="0.9">FED INFLATION</text>
  <path d="M274,88 A37,37 0 0,1 348,88" fill="none" stroke="#334155" stroke-width="10"/>
  <path d="M274,88 A37,37 0 0,1 301,52" fill="none" stroke="#0F766E" stroke-width="10"/>
  <path d="M302,52 A37,37 0 0,1 331,56" fill="none" stroke="#D97706" stroke-width="10"/>
  <path d="M332,57 A37,37 0 0,1 348,88" fill="none" stroke="#DC2626" stroke-width="10"/>
  <!-- Needle -->
  <line x1="311" y1="88" x2="338" y2="63" stroke="#FAF6EE" stroke-width="3" stroke-linecap="round"/>
  <circle cx="311" cy="88" r="5" fill="#DC2626" stroke="#FAF6EE" stroke-width="1.8"/>
  <text x="311" y="121" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="24" font-weight="800" fill="#FCA5A5">3.8%</text>
  <text x="311" y="138" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="8.5" font-weight="700" fill="#94A3B8" letter-spacing="0.6">TARGET: 2.0%</text>

  <!-- RIGHT: Courtroom Gavel & 10/12 Verdict -->
  <rect x="375" y="10" width="77" height="138" rx="4" fill="#FFFDF8" stroke="#C9BEA8" stroke-width="1.4"/>
  <text x="413.5" y="28" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="8.8" font-weight="800" fill="#475569" letter-spacing="0.7">HUAWEI</text>
  <!-- Gavel -->
  <g transform="translate(412,67) rotate(-32)">
    <rect x="-16" y="-9" width="32" height="15" rx="2.5" fill="#131A26"/>
    <rect x="-20" y="-10.5" width="5.5" height="18" rx="1.5" fill="#B45309"/>
    <rect x="14.5" y="-10.5" width="5.5" height="18" rx="1.5" fill="#B45309"/>
    <rect x="-3.5" y="6" width="7" height="27" rx="2" fill="#7C2D12"/>
  </g>
  <rect x="389" y="90" width="49" height="7" rx="2" fill="#131A26"/>
  <rect x="382" y="106" width="63" height="28" rx="3.5" fill="#B91C1C"/>
  <text x="413.5" y="125.5" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="16" font-weight="800" fill="#FFFFFF">10/12</text>
  <text x="413.5" y="144" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="7.5" font-weight="700" fill="#64748B" letter-spacing="0.5">GUILTY</text>
</svg>
'''

SVG_SPACE = '''
<svg viewBox="0 0 460 158" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Shenzhou-24 to Tiangong, Euclid 630M yr quasar, and ESA Hera over Dimorphos crater">
  <defs>
    <linearGradient id="spaceBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#091024"/>
      <stop offset="55%" stop-color="#16274D"/>
      <stop offset="100%" stop-color="#0B1730"/>
    </linearGradient>
    <radialGradient id="quasarGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FEF08A" stop-opacity="1"/>
      <stop offset="36%" stop-color="#F59E0B" stop-opacity="0.82"/>
      <stop offset="100%" stop-color="#F59E0B" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="earthRim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#1D4ED8"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>
  </defs>
  <rect width="460" height="158" fill="url(#spaceBg)"/>
  <g fill="#E2E8F0">
    <circle cx="20" cy="20" r="1.2"/><circle cx="64" cy="15" r="1.0"/><circle cx="122" cy="24" r="1.3"/>
    <circle cx="190" cy="18" r="1.1"/><circle cx="228" cy="106" r="1.2"/><circle cx="318" cy="26" r="1.1"/>
    <circle cx="346" cy="110" r="1.0"/><circle cx="440" cy="22" r="1.3"/><circle cx="156" cy="96" r="1.0"/>
    <circle cx="244" cy="32" r="0.9"/><circle cx="40" cy="76" r="1.1"/><circle cx="396" cy="14" r="0.9"/>
  </g>
  <g stroke="#334155" stroke-width="1" stroke-dasharray="3,3" opacity="0.85">
    <line x1="214" y1="10" x2="214" y2="148"/>
    <line x1="332" y1="10" x2="332" y2="148"/>
  </g>

  <!-- LEFT: Earth limb + Shenzhou-24 ascending to Tiangong -->
  <path d="M-10,160 Q90,104 208,160 Z" fill="url(#earthRim)" opacity="0.92"/>
  <path d="M-10,160 Q90,98 208,160" fill="none" stroke="#7DD3FC" stroke-width="2.4" opacity="0.8"/>
  <path d="M36,128 Q78,70 150,48" fill="none" stroke="#FBBF24" stroke-width="2" stroke-dasharray="4.5,3"/>
  <!-- Shenzhou-24 Rocket -->
  <g transform="translate(68,88) rotate(36)">
    <polygon points="-5,18 5,18 0,40" fill="#F97316"/>
    <polygon points="-2.5,18 2.5,18 0,30" fill="#FEF08A"/>
    <rect x="-5.5" y="-14" width="11" height="32" rx="2.5" fill="#F8FAFC"/>
    <polygon points="-5.5,-14 5.5,-14 0,-26" fill="#DC2626"/>
    <rect x="-5.5" y="2" width="11" height="5" fill="#1D4ED8"/>
    <polygon points="-5.5,12 -12,20 -5.5,18" fill="#DC2626"/>
    <polygon points="5.5,12 12,20 5.5,18" fill="#DC2626"/>
  </g>
  <!-- Tiangong Space Station -->
  <g transform="translate(156,48)">
    <rect x="-42" y="-18" width="29" height="9.5" fill="#2563EB" stroke="#93C5FD" stroke-width="1"/>
    <rect x="13" y="-18" width="29" height="9.5" fill="#2563EB" stroke="#93C5FD" stroke-width="1"/>
    <rect x="-42" y="8.5" width="29" height="9.5" fill="#2563EB" stroke="#93C5FD" stroke-width="1"/>
    <rect x="13" y="8.5" width="29" height="9.5" fill="#2563EB" stroke="#93C5FD" stroke-width="1"/>
    <rect x="-25" y="-5" width="50" height="10" rx="2.5" fill="#F8FAFC"/>
    <rect x="-6" y="-15" width="12" height="30" rx="2.5" fill="#E2E8F0"/>
    <circle cx="0" cy="0" r="3.5" fill="#0EA5E9"/>
  </g>
  <!-- Mission badge -->
  <rect x="10" y="10" width="114" height="23" rx="3.5" fill="#1D4ED8"/>
  <circle cx="21" cy="21.5" r="4" fill="#DC2626"/>
  <circle cx="31" cy="21.5" r="4" fill="#10B981"/>
  <text x="79" y="25.5" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="10.5" font-weight="800" fill="#FFFFFF" letter-spacing="0.5">SHENZHOU-24</text>
  <text x="156" y="84" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="9.5" font-weight="800" fill="#BAE6FD" letter-spacing="0.7">TIANGONG</text>

  <!-- CENTER: Euclid Distant Quasar (630M yr) -->
  <text x="273" y="22" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="8.8" font-weight="800" fill="#FDE68A" letter-spacing="0.7">EUCLID QUASAR</text>
  <circle cx="273" cy="68" r="40" fill="url(#quasarGlow)"/>
  <line x1="238" y1="33" x2="308" y2="103" stroke="#FDE047" stroke-width="2.8" stroke-linecap="round" opacity="0.9"/>
  <line x1="273" y1="28" x2="273" y2="108" stroke="#FEF08A" stroke-width="1.2" opacity="0.55"/>
  <line x1="234" y1="68" x2="312" y2="68" stroke="#FEF08A" stroke-width="1.2" opacity="0.55"/>
  <ellipse cx="273" cy="68" rx="24" ry="8.5" transform="rotate(-42 273 68)" fill="none" stroke="#FBBF24" stroke-width="1.8"/>
  <circle cx="273" cy="68" r="6.5" fill="#FFFFFF"/>
  <rect x="226" y="118" width="94" height="28" rx="3.5" fill="#F59E0B"/>
  <text x="273" y="137" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="13.5" font-weight="800" fill="#0F172A">630M YR</text>

  <!-- RIGHT: ESA Hera over Dimorphos Crater -->
  <text x="396" y="22" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="8.8" font-weight="800" fill="#93C5FD" letter-spacing="0.6">HERA · DIMORPHOS</text>
  <g transform="translate(396,49)">
    <rect x="-40" y="-5" width="29" height="10" fill="#38BDF8" stroke="#E0F2FE" stroke-width="0.9"/>
    <rect x="11" y="-5" width="29" height="10" fill="#38BDF8" stroke="#E0F2FE" stroke-width="0.9"/>
    <rect x="-10" y="-9" width="20" height="18" rx="2.5" fill="#F59E0B" stroke="#FEF3C7" stroke-width="1.1"/>
    <circle cx="0" cy="0" r="3.8" fill="#1E293B"/>
  </g>
  <polygon points="396,60 360,108 432,108" fill="#38BDF8" opacity="0.24"/>
  <path d="M342,156 Q348,104 396,101 Q444,104 452,156 Z" fill="#64748B" stroke="#CBD5E1" stroke-width="1.4"/>
  <ellipse cx="396" cy="119" rx="25" ry="10" fill="#334155" stroke="#FBBF24" stroke-width="1.8"/>
  <ellipse cx="396" cy="120" rx="13" ry="4.8" fill="#1E293B"/>
  <circle cx="365" cy="136" r="4.5" fill="#475569"/><circle cx="428" cy="137" r="4" fill="#475569"/>
  <text x="396" y="147" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="9.5" font-weight="800" fill="#FEF08A" letter-spacing="0.6">DART CRATER</text>
</svg>
'''

SVG_MIDEAST = '''
<svg viewBox="0 0 300 108" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Gulf, Red Sea, and Libya alert map">
  <rect width="300" height="108" fill="#183252"/>
  <!-- Landmasses: Libya/NE Africa left, Arabian Peninsula center, Iran top-right -->
  <path d="M0,22 L52,22 L70,54 L76,108 L0,108 Z" fill="#E6D6B8" stroke="#B59E7A" stroke-width="1.2"/>
  <path d="M82,16 L138,14 L182,34 L222,56 L208,98 L116,108 L100,58 Z" fill="#EFE3CE" stroke="#B59E7A" stroke-width="1.2"/>
  <path d="M178,0 L300,0 L300,58 L254,55 L220,35 L188,16 Z" fill="#DECBA9" stroke="#B59E7A" stroke-width="1.2"/>
  <!-- Sea Labels -->
  <text x="87" y="78" transform="rotate(66 87 78)" font-family="Liberation Sans, sans-serif" font-size="7.5" font-weight="800" fill="#93C5FD" letter-spacing="0.8">RED SEA</text>
  <text x="225" y="46" transform="rotate(24 225 46)" font-family="Liberation Sans, sans-serif" font-size="7.5" font-weight="800" fill="#93C5FD" letter-spacing="0.6">GULF</text>

  <!-- Radar Alert Rings -->
  <!-- Kuwait -->
  <g transform="translate(174,30)">
    <circle r="14" fill="#DC2626" opacity="0.2"/><circle r="8.5" fill="none" stroke="#DC2626" stroke-width="1.4"/>
    <circle r="3.5" fill="#B91C1C"/>
  </g>
  <!-- Bahrain -->
  <g transform="translate(202,48)">
    <circle r="14" fill="#DC2626" opacity="0.2"/><circle r="8.5" fill="none" stroke="#DC2626" stroke-width="1.4"/>
    <circle r="3.5" fill="#B91C1C"/>
  </g>
  <!-- Riyadh -->
  <g transform="translate(154,60)">
    <circle r="15" fill="#DC2626" opacity="0.2"/><circle r="9" fill="none" stroke="#C2410C" stroke-width="1.5"/>
    <circle r="3.6" fill="#C2410C"/>
  </g>
  <!-- Hodeidah -->
  <g transform="translate(114,90)">
    <circle r="12" fill="#DC2626" opacity="0.22"/><circle r="7.5" fill="none" stroke="#DC2626" stroke-width="1.4"/>
    <circle r="3.2" fill="#B91C1C"/>
  </g>
  <!-- Benghazi -->
  <g transform="translate(30,44)">
    <circle r="11" fill="#C2410C" opacity="0.22"/><circle r="6.5" fill="none" stroke="#C2410C" stroke-width="1.4"/>
    <circle r="3" fill="#9A3412"/>
  </g>

  <!-- High-contrast pill labels -->
  <rect x="6" y="62" width="54" height="13" rx="2" fill="#FFFDF8" opacity="0.9"/>
  <text x="33" y="71.5" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8" font-weight="800" fill="#131A26">BENGHAZI</text>

  <rect x="114" y="18" width="44" height="13" rx="2" fill="#FFFDF8" opacity="0.92"/>
  <text x="136" y="27.5" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8" font-weight="800" fill="#131A26">KUWAIT</text>

  <rect x="133" y="72" width="44" height="13" rx="2" fill="#FFFDF8" opacity="0.92"/>
  <text x="155" y="81.5" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8" font-weight="800" fill="#131A26">RIYADH</text>

  <rect x="217" y="62" width="52" height="14" rx="2" fill="#0F172A" opacity="0.88"/>
  <text x="243" y="72" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8.2" font-weight="800" fill="#FFFFFF">BAHRAIN</text>

  <rect x="130" y="90" width="58" height="13" rx="2" fill="#7C2D12"/>
  <text x="159" y="99.5" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8" font-weight="800" fill="#FFFFFF">HODEIDAH</text>

  <!-- Iran Warning Pill -->
  <rect x="206" y="8" width="86" height="22" rx="3.5" fill="#C2410C"/>
  <text x="249" y="22.5" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="9.5" font-weight="800" fill="#FFFFFF" letter-spacing="0.5">IRAN ALERT</text>
</svg>
'''

SVG_EUROPE = '''
<svg viewBox="0 0 300 108" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Russian war toll 490,334, Kyiv 115B funding, UK sabotage shield">
  <rect width="300" height="108" fill="#F3EDE2"/>
  <g stroke="#DBD0BC" stroke-width="0.9">
    <line x1="12" y1="86" x2="164" y2="86"/>
    <line x1="12" y1="62" x2="164" y2="62" stroke-dasharray="2.5,2.5"/>
    <line x1="12" y1="38" x2="164" y2="38" stroke-dasharray="2.5,2.5"/>
  </g>
  <!-- Bold Toll Callout clearly above bars (no collision!) -->
  <rect x="12" y="8" width="108" height="26" rx="3.5" fill="#991B1B"/>
  <text x="66" y="26" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="16.5" font-weight="800" fill="#FFFFFF">490,334</text>
  <!-- Rising Toll Bars (positioned cleanly below/right of badge) -->
  <rect x="16" y="70" width="20" height="16" rx="1.5" fill="#94A3B8"/>
  <rect x="43" y="60" width="20" height="26" rx="1.5" fill="#64748B"/>
  <rect x="70" y="49" width="20" height="37" rx="1.5" fill="#B91C1C"/>
  <rect x="97" y="38" width="20" height="48" rx="1.5" fill="#991B1B"/>
  <rect x="126" y="14" width="24" height="72" rx="1.5" fill="#7F1D1D"/>
  <text x="84" y="100" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8.5" font-weight="800" fill="#475569" letter-spacing="0.5">EST. RUSSIAN KILLED</text>

  <line x1="166" y1="8" x2="166" y2="100" stroke="#D2C6B2" stroke-width="1.1"/>

  <!-- Top Right: Kyiv €115B Pill -->
  <rect x="176" y="10" width="114" height="40" rx="4" fill="#1E3A8A"/>
  <rect x="176" y="44" width="114" height="6" rx="1.5" fill="#FACC15"/>
  <text x="233" y="30" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="17.5" font-weight="800" fill="#FFFFFF">€115B</text>
  <text x="233" y="41" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="7.8" font-weight="800" fill="#DBEAFE" letter-spacing="0.6">KYIV 2027 NEED</text>

  <!-- Bottom Right: UK Security Shield -->
  <rect x="176" y="57" width="114" height="41" rx="4" fill="#131A26"/>
  <path d="M195,64 L207,68 L207,79 C207,85 201,89 195,92 C189,89 183,85 183,79 L183,68 Z" fill="#D97706"/>
  <text x="195" y="83.5" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="13" font-weight="900" fill="#131A26">!</text>
  <text x="249" y="75" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="9" font-weight="800" fill="#FDE68A" letter-spacing="0.4">UK SABOTAGE</text>
  <text x="249" y="89" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8.2" font-weight="700" fill="#CBD5E1" letter-spacing="0.4">FIRM ALERT</text>
</svg>
'''

SVG_CLIMATE = '''
<svg viewBox="0 0 300 108" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="+2.0C 6-day streak thermometer and Iowa controlled blast">
  <defs>
    <linearGradient id="climSky" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#E2F3EF"/>
      <stop offset="65%" stop-color="#FEF3C7"/>
      <stop offset="100%" stop-color="#FDE6D8"/>
    </linearGradient>
  </defs>
  <rect width="300" height="108" fill="url(#climSky)"/>
  <!-- Curved Earth Horizon -->
  <path d="M-10,108 Q105,78 220,108 Z" fill="#0F766E"/>
  <path d="M-10,108 Q105,74 220,108" fill="none" stroke="#14B8A6" stroke-width="1.8"/>

  <!-- Thermometer -->
  <rect x="18" y="12" width="14" height="68" rx="7" fill="#FFFFFF" stroke="#131A26" stroke-width="1.7"/>
  <circle cx="25" cy="85" r="12" fill="#DC2626" stroke="#131A26" stroke-width="1.7"/>
  <rect x="21.5" y="20" width="7" height="62" rx="3.5" fill="#DC2626"/>
  <!-- +2.0C Threshold line -->
  <line x1="36" y1="36" x2="206" y2="36" stroke="#B91C1C" stroke-width="1.6" stroke-dasharray="4.5,2.5"/>
  <rect x="39" y="10" width="64" height="22" rx="3.5" fill="#B91C1C"/>
  <text x="71" y="25.5" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="13.5" font-weight="800" fill="#FFFFFF">+2.0°C</text>

  <!-- 6 consecutive red day-bars -->
  <g>
    <rect x="108" y="28" width="12" height="55" rx="1.5" fill="#DC2626"/>
    <rect x="124" y="26" width="12" height="57" rx="1.5" fill="#DC2626"/>
    <rect x="140" y="23" width="12" height="60" rx="1.5" fill="#B91C1C"/>
    <rect x="156" y="24" width="12" height="59" rx="1.5" fill="#B91C1C"/>
    <rect x="172" y="21" width="12" height="62" rx="1.5" fill="#991B1B"/>
    <rect x="188" y="18" width="12" height="65" rx="1.5" fill="#7F1D1D"/>
  </g>
  <rect x="48" y="89" width="154" height="15" rx="2.5" fill="#0B524C"/>
  <text x="125" y="99.5" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8.5" font-weight="800" fill="#FFFFFF" letter-spacing="0.6">6 DAYS AT +2°C · COP31</text>

  <!-- Right: Iowa controlled blast plume -->
  <line x1="214" y1="8" x2="214" y2="100" stroke="#CBD5E1" stroke-width="1.1"/>
  <rect x="220" y="84" width="74" height="24" fill="#334155"/>
  <path d="M252,84 L249,60 L265,60 L262,84 Z" fill="#94A3B8"/>
  <circle cx="245" cy="49" r="13" fill="#64748B"/>
  <circle cx="257" cy="38" r="16" fill="#475569"/>
  <circle cx="270" cy="49" r="13" fill="#64748B"/>
  <circle cx="257" cy="52" r="10" fill="#F59E0B" opacity="0.88"/>
  <text x="257" y="99" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="9" font-weight="800" fill="#FEF08A" letter-spacing="0.5">IOWA · 5T</text>
</svg>
'''

SVG_APAC = '''
<svg viewBox="0 0 300 108" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Australia-Solomons pact, Indonesia mine rescue, Bangladesh +36% wage">
  <rect width="300" height="108" fill="#0B3B4E"/>
  <path d="M0,74 Q25,65 50,74 T100,74 T150,74 T200,74 T250,74 T300,74 L300,108 L0,108 Z" fill="#0F5266"/>
  <path d="M0,88 Q25,80 50,88 T100,88 T150,88 T200,88 T250,88 T300,88 L300,108 L0,108 Z" fill="#155E75"/>

  <!-- LEFT: Australia-Solomons Treaty Seal -->
  <rect x="10" y="12" width="102" height="84" rx="4" fill="#FAF6EE" stroke="#047857" stroke-width="1.6"/>
  <line x1="18" y1="26" x2="66" y2="26" stroke="#94A3B8" stroke-width="2.4"/>
  <line x1="18" y1="35" x2="58" y2="35" stroke="#CBD5E1" stroke-width="2.4"/>
  <line x1="18" y1="44" x2="62" y2="44" stroke="#CBD5E1" stroke-width="2.4"/>
  <circle cx="85" cy="40" r="17" fill="#047857" stroke="#FBBF24" stroke-width="2.2"/>
  <text x="85" y="44" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="9.5" font-weight="800" fill="#FFFFFF">AU·SB</text>
  <rect x="16" y="68" width="90" height="20" rx="3" fill="#065F46"/>
  <text x="61" y="81.5" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="9" font-weight="800" fill="#ECFDF5" letter-spacing="0.5">PACIFIC PACT</text>

  <!-- CENTER: Flooded Mine Headlamp Beam -->
  <path d="M122,96 L122,42 A38,32 0 0,1 198,42 L198,96 Z" fill="#131A26" stroke="#64748B" stroke-width="1.5"/>
  <polygon points="144,41 193,59 193,85 144,47" fill="#FDE047" opacity="0.44"/>
  <circle cx="142" cy="43" r="6" fill="#FACC15" stroke="#FFFFFF" stroke-width="1.4"/>
  <path d="M123,77 Q135,71 147,77 T172,77 T197,77 L197,96 L123,96 Z" fill="#0EA5E9" opacity="0.82"/>
  <text x="160" y="91" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8.5" font-weight="800" fill="#FFFFFF" letter-spacing="0.5">MINE RESCUE</text>

  <!-- RIGHT: +36% Wage Pill & DPRK tag -->
  <rect x="208" y="12" width="82" height="52" rx="4" fill="#047857" stroke="#6EE7B7" stroke-width="1.4"/>
  <text x="249" y="39" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="21" font-weight="800" fill="#FFFFFF">+36%</text>
  <text x="249" y="55" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8" font-weight="800" fill="#D1FAE5" letter-spacing="0.5">BD WAGE</text>
  <rect x="208" y="70" width="82" height="26" rx="3.5" fill="#131A26"/>
  <text x="249" y="86.5" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8.8" font-weight="800" fill="#FCA5A5" letter-spacing="0.4">DPRK · ENVOY</text>
</svg>
'''

SVG_AMERICAS = '''
<svg viewBox="0 0 300 108" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="US courthouse 14th Amendment block, Cartagena rescue beacon, Poundland 12k jobs">
  <rect width="300" height="108" fill="#EEF2FA"/>
  <g stroke="#CBD5E1" stroke-width="1">
    <line x1="114" y1="10" x2="114" y2="98"/>
    <line x1="206" y1="10" x2="206" y2="98"/>
  </g>

  <!-- LEFT: US Courthouse + 14th Amendment Gavel -->
  <polygon points="14,34 60,12 106,34" fill="#312E81"/>
  <rect x="16" y="34" width="88" height="5" fill="#4338CA"/>
  <g fill="#FFFFFF" stroke="#4338CA" stroke-width="1.2">
    <rect x="24" y="39" width="10" height="34"/>
    <rect x="43" y="39" width="10" height="34"/>
    <rect x="67" y="39" width="10" height="34"/>
    <rect x="86" y="39" width="10" height="34"/>
  </g>
  <rect x="14" y="73" width="92" height="6" fill="#1E1B4B"/>
  <g transform="translate(60,55) rotate(-25)">
    <rect x="-11" y="-5.5" width="22" height="9.5" rx="1.8" fill="#B91C1C"/>
    <rect x="-2.2" y="4" width="4.4" height="15" rx="1" fill="#7C2D12"/>
  </g>
  <rect x="14" y="82" width="92" height="18" rx="3" fill="#4338CA"/>
  <text x="60" y="94.5" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="9" font-weight="800" fill="#FFFFFF" letter-spacing="0.4">14TH BLOCKED</text>

  <!-- CENTER: Cartagena Rescue Beacon -->
  <circle cx="160" cy="46" r="31" fill="#0D9488" opacity="0.15"/>
  <circle cx="160" cy="46" r="21" fill="none" stroke="#0D9488" stroke-width="1.8" stroke-dasharray="4.5,2.5"/>
  <circle cx="160" cy="46" r="11" fill="#0F766E"/>
  <path d="M155,46 L159,50 L166,41" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="160" y="89" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8.8" font-weight="800" fill="#131A26" letter-spacing="0.4">CARTAGENA</text>
  <text x="160" y="100" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8" font-weight="800" fill="#0F766E">HOSTAGES FREED</text>

  <!-- RIGHT: Poundland Shuttered Storefront (12k jobs) -->
  <rect x="215" y="12" width="76" height="60" rx="3.5" fill="#1E293B"/>
  <g>
    <rect x="215" y="12" width="12.6" height="13" fill="#4338CA"/>
    <rect x="227.6" y="12" width="12.7" height="13" fill="#E2E8F0"/>
    <rect x="240.3" y="12" width="12.7" height="13" fill="#4338CA"/>
    <rect x="253" y="12" width="12.7" height="13" fill="#E2E8F0"/>
    <rect x="265.7" y="12" width="12.7" height="13" fill="#4338CA"/>
    <rect x="278.4" y="12" width="12.6" height="13" fill="#E2E8F0"/>
  </g>
  <g stroke="#64748B" stroke-width="1.8">
    <line x1="221" y1="33" x2="285" y2="33"/>
    <line x1="221" y1="42" x2="285" y2="42"/>
    <line x1="221" y1="51" x2="285" y2="51"/>
    <line x1="221" y1="60" x2="285" y2="60"/>
  </g>
  <rect x="215" y="76" width="76" height="24" rx="3.5" fill="#131A26"/>
  <text x="253" y="92" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="12" font-weight="800" fill="#FDE68A">12K JOBS</text>
</svg>
'''

SVG_TECH = '''
<svg viewBox="0 0 300 108" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="1M SpaceX satellites, EU medicines emblem, PSG football pitch">
  <rect width="300" height="108" fill="#FAF6EE"/>

  <!-- LEFT: SpaceX 1M Satellite Constellation -->
  <rect x="0" y="0" width="136" height="108" fill="#0F172A"/>
  <path d="M-8,108 Q68,68 144,108 Z" fill="#1D4ED8"/>
  <path d="M-8,108 Q68,64 144,108" fill="none" stroke="#60A5FA" stroke-width="1.8"/>
  <path d="M6,70 Q68,18 130,66" fill="none" stroke="#94A3B8" stroke-width="1.1" stroke-dasharray="3.5,2.5"/>
  <path d="M10,54 Q68,4 126,48" fill="none" stroke="#F59E0B" stroke-width="1.3" opacity="0.85"/>
  <g fill="#FEF08A">
    <rect x="22" y="48" width="6" height="3.5"/><rect x="44" y="33" width="6" height="3.5"/>
    <rect x="68" y="26" width="6" height="3.5"/><rect x="92" y="32" width="6" height="3.5"/>
    <rect x="112" y="44" width="6" height="3.5"/><rect x="34" y="21" width="5" height="3"/>
    <rect x="82" y="16" width="5" height="3"/><rect x="104" y="26" width="5" height="3"/>
  </g>
  <rect x="22" y="71" width="92" height="27" rx="3.5" fill="#B45309"/>
  <text x="68" y="89.5" text-anchor="middle" font-family="Liberation Sans, DejaVu Sans, sans-serif" font-size="14.5" font-weight="800" fill="#FFFFFF">1M SATS</text>

  <!-- CENTER: EU Medical Capsule & Cross -->
  <rect x="142" y="10" width="74" height="88" rx="4" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.3"/>
  <rect x="172" y="20" width="14" height="36" rx="2.5" fill="#1D4ED8"/>
  <rect x="161" y="31" width="36" height="14" rx="2.5" fill="#1D4ED8"/>
  <g transform="translate(190,57) rotate(-30)">
    <rect x="-12" y="-5.5" width="12" height="11" rx="4.5" fill="#B45309"/>
    <rect x="-1" y="-5.5" width="12" height="11" rx="4.5" fill="#FFFFFF" stroke="#1E3A8A" stroke-width="1.1"/>
  </g>
  <text x="179" y="88" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="9" font-weight="800" fill="#1E3A8A" letter-spacing="0.5">EU MEDS</text>

  <!-- RIGHT: Football Pitch & PSG ACL Marker -->
  <rect x="222" y="10" width="70" height="88" rx="4" fill="#047857"/>
  <rect x="227" y="16" width="60" height="76" fill="none" stroke="#A7F3D0" stroke-width="1.3"/>
  <line x1="227" y1="54" x2="287" y2="54" stroke="#A7F3D0" stroke-width="1.3"/>
  <circle cx="257" cy="54" r="10.5" fill="none" stroke="#A7F3D0" stroke-width="1.3"/>
  <rect x="242" y="16" width="30" height="12" fill="none" stroke="#A7F3D0" stroke-width="1.2"/>
  <rect x="229" y="67" width="56" height="19" rx="3" fill="#B91C1C"/>
  <text x="257" y="80" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="9.5" font-weight="800" fill="#FFFFFF">PSG · ACL</text>
</svg>
'''


HERO_CARDS = [
    {
        "num": "01",
        "tag": "TRADE & ECONOMY · US / GLOBAL",
        "color": "#B91C1C",
        "svg": SVG_TRADE,
        "headline": "US Proposes Tariffs on 14 Economies as Fed Inflation Hits 3.8%",
        "subtext": "USTR targets China and EU over excess industrial capacity; US jury convicts Huawei on 10 of 12 counts.",
    },
    {
        "num": "02",
        "tag": "SPACE & SCIENCE · CHINA / PAKISTAN / ESA",
        "color": "#1D4ED8",
        "svg": SVG_SPACE,
        "headline": "Shenzhou-24 Carries Pakistan's First Astronaut to Tiangong",
        "subtext": "ESA's Hera captures Dimorphos DART crater close-ups; Euclid discovers record quasar 630M years after Big Bang.",
    },
]

ROW2_CARDS = [
    {
        "num": "03",
        "tag": "MIDDLE EAST & AFRICA · IRAN / GULF / LIBYA",
        "color": "#C2410C",
        "svg": SVG_MIDEAST,
        "headline": "US Urges Citizens to Leave Iran After Gulf Attacks",
        "subtext": "Strikes hit Bahrain, Kuwait & Riyadh; Saudi coalition hits Hodeidah as Houthis near Aden; 2 Libyan troops die in Benghazi.",
    },
    {
        "num": "04",
        "tag": "EUROPE & WAR · UKRAINE / RUSSIA / UK",
        "color": "#991B1B",
        "svg": SVG_EUROPE,
        "headline": "Leaked Data: 490,334 Russian Troops Killed in Ukraine",
        "subtext": "Kyiv seeks €115B for 2027; UK warns firms of Russian sabotage; Puigdemont sets Dec 12 Spain return.",
    },
    {
        "num": "05",
        "tag": "CLIMATE & ENERGY · GLOBAL / US",
        "color": "#0F766E",
        "svg": SVG_CLIMATE,
        "headline": "COP31 Ends Without Pact; World Logs 6 Days at +2°C",
        "subtext": "First six-day streak 2°C above pre-industrial; US Army safely detonates 5 tons of unstable lead azide in Iowa.",
    },
]

ROW3_CARDS = [
    {
        "num": "06",
        "tag": "ASIA-PACIFIC · AUSTRALIA / INDONESIA / DPRK",
        "color": "#047857",
        "svg": SVG_APAC,
        "headline": "Australia–Solomons Pact; Indonesia Mine Rescue",
        "subtext": "Security treaty counters China; rescuers search flooded Indonesian gold mine; Bangladesh hikes garment wage 36%; DPRK expels Swiss envoy.",
    },
    {
        "num": "07",
        "tag": "AMERICAS & UK · COLOMBIA / US / UK",
        "color": "#4338CA",
        "svg": SVG_AMERICAS,
        "headline": "Colombia Frees Hostages; Judge Blocks Citizenship Curb",
        "subtext": "Cartagena raid saves supermarket hostages; 2nd US judge halts birthright order; Poundland enters UK administration.",
    },
    {
        "num": "08",
        "tag": "TECH, HEALTH & SPORT · GLOBAL",
        "color": "#B45309",
        "svg": SVG_TECH,
        "headline": "FCC Clears 1M SpaceX Satellites; EU Medicines Overhaul",
        "subtext": "1Password confirms customer data breach (vaults safe); EU backs shortage law; PSG lose Doue & Kvaratskhelia to ACLs.",
    },
]


def render_card(card: dict, variant: str) -> str:
    tag = html.escape(card["tag"])
    headline = html.escape(card["headline"])
    subtext = html.escape(card["subtext"])
    color = card["color"]
    num = card["num"]
    return f'''
    <article class="card card-{variant}" style="--accent:{color};" data-num="{num}">
      <div class="card-head">
        <span class="tag"><span class="tag-dot"></span>{tag}</span>
        <span class="card-num">{num}</span>
      </div>
      <div class="art-frame">{card["svg"]}</div>
      <h2 class="headline">{headline}</h2>
      <p class="subtext">{subtext}</p>
    </article>
    '''


def build_html() -> str:
    hero_html = "".join(render_card(c, "hero") for c in HERO_CARDS)
    row2_html = "".join(render_card(c, "std") for c in ROW2_CARDS)
    row3_html = "".join(render_card(c, "std") for c in ROW3_CARDS)

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Wednesday, 25 November 2026 — World News</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1024px;
    height: 1024px;
    background: #FAF6EE;
    color: #131A26;
    font-family: "Liberation Sans", "DejaVu Sans", sans-serif;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
  }}

  .page {{
    width: 1024px;
    height: 1024px;
    padding: 16px 18px 14px 18px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #FAF6EE;
  }}

  /* MASTHEAD */
  .masthead {{
    display: flex;
    flex-direction: column;
    gap: 4px;
  }}
  .masthead-top-rule {{
    height: 4px;
    border-top: 2.5px solid #131A26;
    border-bottom: 1px solid #131A26;
  }}
  .kicker-row {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    margin-top: 2px;
  }}
  .kicker-line {{
    flex: 1;
    height: 1px;
    background: #C9BEA8;
  }}
  .kicker {{
    font-size: 11.5px;
    font-weight: 800;
    letter-spacing: 2.2px;
    color: #B91C1C;
    text-transform: uppercase;
  }}
  .title {{
    font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif;
    font-size: 47px;
    font-weight: 700;
    line-height: 1.04;
    letter-spacing: -0.45px;
    text-align: center;
    color: #131A26;
    margin: 1px 0 3px 0;
  }}
  .dateline {{
    background: #131A26;
    color: #FAF6EE;
    height: 25px;
    padding: 0 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.15px;
    text-transform: uppercase;
  }}
  .dateline-right {{
    color: #FDE68A;
  }}

  /* GRIDS */
  .row-hero {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    height: 308px;
  }}
  .row-std {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 11px;
    height: 256px;
  }}

  /* CARDS */
  .card {{
    background: #FFFDF8;
    border: 1px solid #D6CCB8;
    border-top: 3.5px solid var(--accent);
    border-radius: 3px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }}
  .card-hero {{
    padding: 9px 12px 10px 12px;
  }}
  .card-std {{
    padding: 7px 10px 8px 10px;
  }}

  .card-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    margin-bottom: 6px;
  }}
  .card-std .card-head {{
    margin-bottom: 5px;
  }}
  .tag {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-weight: 800;
    text-transform: uppercase;
    color: var(--accent);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .card-hero .tag {{
    font-size: 10.5px;
    letter-spacing: 0.75px;
  }}
  .card-std .tag {{
    font-size: 9.2px;
    letter-spacing: 0.35px;
  }}
  .tag-dot {{
    width: 6px;
    height: 6px;
    border-radius: 1px;
    background: var(--accent);
    flex-shrink: 0;
  }}
  .card-num {{
    font-family: "Liberation Serif", "DejaVu Serif", serif;
    font-size: 11px;
    font-weight: 700;
    color: #94A3B8;
    flex-shrink: 0;
  }}

  .art-frame {{
    width: 100%;
    border: 1px solid #DDD3C0;
    border-radius: 2px;
    overflow: hidden;
    flex-shrink: 0;
    line-height: 0;
    background: #F4EFE5;
  }}
  .card-hero .art-frame {{
    height: 158px;
  }}
  .card-std .art-frame {{
    height: 108px;
  }}
  .art-frame svg {{
    width: 100%;
    height: 100%;
    display: block;
  }}

  .headline {{
    font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif;
    font-weight: 700;
    color: #131A26;
  }}
  .card-hero .headline {{
    font-size: 22px;
    line-height: 1.16;
    letter-spacing: -0.25px;
    margin-top: 9px;
  }}
  .card-std .headline {{
    font-size: 16.5px;
    line-height: 1.16;
    letter-spacing: -0.2px;
    margin-top: 8px;
  }}

  .subtext {{
    color: #243244;
    font-family: "Liberation Sans", "DejaVu Sans", sans-serif;
  }}
  .card-hero .subtext {{
    font-size: 13.5px;
    line-height: 1.36;
    margin-top: 7px;
  }}
  .card-std .subtext {{
    font-size: 12.2px;
    line-height: 1.34;
    margin-top: 6px;
  }}

  /* FOOTER */
  .footer {{
    border-top: 1.8px solid #131A26;
    padding-top: 6px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 1.05px;
    color: #1E293B;
    text-transform: uppercase;
  }}
</style>
</head>
<body>
  <main class="page">
    <header class="masthead">
      <div class="masthead-top-rule"></div>
      <div class="kicker-row">
        <span class="kicker-line"></span>
        <span class="kicker">WORLD NEWS · ONE DAY IN ONE IMAGE</span>
        <span class="kicker-line"></span>
      </div>
      <h1 class="title">Wednesday, 25 November 2026</h1>
      <div class="dateline">
        <span>8 KEY FRONTS · 6 CONTINENTS · VERIFIED WIRE REPORTS</span>
        <span class="dateline-right">EDITION: 25 NOV 2026</span>
      </div>
    </header>

    <section class="row-hero" aria-label="Lead stories">
      {hero_html}
    </section>

    <section class="row-std" aria-label="Global fronts row 2">
      {row2_html}
    </section>

    <section class="row-std" aria-label="Global fronts row 3">
      {row3_html}
    </section>

    <footer class="footer">
      <span>WORLD NEWS SUMMARY · WEDNESDAY 25 NOVEMBER 2026</span>
      <span>VERIFIED 25 NOV 2026 WIRE REPORTS</span>
    </footer>
  </main>
  <script>
    (function () {{
      const page = document.querySelector(".page");
      const footer = document.querySelector(".footer");
      const cards = Array.from(document.querySelectorAll(".card")).map((c) => {{
        const sub = c.querySelector(".subtext");
        const head = c.querySelector(".headline");
        const tag = c.querySelector(".tag");
        const svg = c.querySelector("svg");
        const cr = c.getBoundingClientRect();
        const sr = sub.getBoundingClientRect();
        const texts = Array.from(svg.querySelectorAll("text")).map((t) => ({{
          txt: t.textContent.trim(),
          r: t.getBoundingClientRect(),
        }}));
        const svgOverlaps = [];
        for (let i = 0; i < texts.length; i++) {{
          for (let j = i + 1; j < texts.length; j++) {{
            const a = texts[i].r, b = texts[j].r;
            if (a.left < b.right - 1 && a.right > b.left + 1 && a.top < b.bottom - 1 && a.bottom > b.top + 1) {{
              svgOverlaps.push(texts[i].txt + " <> " + texts[j].txt);
            }}
          }}
        }}
        return {{
          num: c.dataset.num,
          clientH: c.clientHeight,
          scrollH: c.scrollHeight,
          overflowY: c.scrollHeight - c.clientHeight,
          subBottomGap: Math.round((cr.bottom - sr.bottom) * 10) / 10,
          headH: Math.round(head.getBoundingClientRect().height * 10) / 10,
          subH: Math.round(sr.height * 10) / 10,
          tagOverflowX: tag.scrollWidth - tag.clientWidth,
          svgOverlaps,
        }};
      }});
      const report = {{
        pageScrollH: page.scrollHeight,
        pageClientH: page.clientHeight,
        footerBottom: Math.round(footer.getBoundingClientRect().bottom * 10) / 10,
        cards,
      }};
      document.body.setAttribute("data-audit", JSON.stringify(report));
    }})();
  </script>
</body>
</html>
'''


def run_chrome(args: list[str]) -> subprocess.CompletedProcess:
    cmd = [
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        *args,
    ]
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def audit_layout() -> dict:
    res = run_chrome([
        "--window-size=1024,1024",
        "--virtual-time-budget=2000",
        "--dump-dom",
        f"file://{TMP_HTML}",
    ])
    m = re.search(r'data-audit="([^"]+)"', res.stdout)
    if not m:
        raise RuntimeError("Layout audit attribute not found in Chrome DOM output")
    return json.loads(html.unescape(m.group(1)))


def measure_ink_bounds(img_path: Path, bg_rgb: tuple[int, int, int] = (250, 246, 238)) -> dict:
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    px = im.load()
    top, bottom, left, right = h, -1, w, -1
    for y in range(h):
        row_has_ink = False
        for x in range(w):
            r, g, b = px[x, y]
            if abs(r - bg_rgb[0]) + abs(g - bg_rgb[1]) + abs(b - bg_rgb[2]) > 8:
                row_has_ink = True
                if x < left:
                    left = x
                if x > right:
                    right = x
        if row_has_ink:
            if y < top:
                top = y
            if y > bottom:
                bottom = y
    return {"width": w, "height": h, "top": top, "bottom": bottom, "left": left, "right": right}


def main() -> int:
    TMP_HTML.write_text(build_html(), encoding="utf-8")

    # 1. Render exact 1024x1024 raw PNG
    run_chrome([
        "--window-size=1024,1024",
        f"--screenshot={TMP_RAW_PNG}",
        f"file://{TMP_HTML}",
    ])

    # 2. Render tall 1024x1400 check PNG
    run_chrome([
        "--window-size=1024,1400",
        f"--screenshot={TMP_TALL_PNG}",
        f"file://{TMP_HTML}",
    ])

    # 3. Optimize 1024x1024 PNG with Pillow
    im = Image.open(TMP_RAW_PNG).convert("RGB")
    if im.size != (1024, 1024):
        raise RuntimeError(f"Expected 1024x1024, got {im.size}")
    im.save(ENTRY_PNG, format="PNG", optimize=True, compress_level=9)

    # 4. Run DOM audit & ink bounds check
    audit = audit_layout()
    ink_1024 = measure_ink_bounds(ENTRY_PNG)
    ink_tall = measure_ink_bounds(TMP_TALL_PNG)
    size_bytes = ENTRY_PNG.stat().st_size

    print(f"Rendered: {ENTRY_PNG}")
    print(f"Dimensions: {im.size[0]}x{im.size[1]} | Size: {size_bytes} bytes ({size_bytes / 1024:.1f} KiB)")
    print(f"1024 ink bounds: top={ink_1024['top']}px bottom={ink_1024['bottom']}px left={ink_1024['left']}px right={ink_1024['right']}px")
    print(f"Tall 1400 ink bounds: top={ink_tall['top']}px bottom={ink_tall['bottom']}px")
    print(f"Page scrollH={audit['pageScrollH']} clientH={audit['pageClientH']} footerBottom={audit['footerBottom']}px")

    ok = True
    for c in audit["cards"]:
        flag = "OK"
        if c["overflowY"] > 0 or c["subBottomGap"] < 6 or c["tagOverflowX"] > 0 or c["svgOverlaps"]:
            flag = "WARN"
            ok = False
        print(
            f"  Card {c['num']}: {flag} | overflowY={c['overflowY']}px "
            f"subBottomGap={c['subBottomGap']}px tagOverflowX={c['tagOverflowX']}px "
            f"headH={c['headH']}px subH={c['subH']}px svgOverlaps={c['svgOverlaps']}"
        )

    if size_bytes >= 900 * 1024:
        print("ERROR: entry.png exceeds 900 KiB budget!")
        ok = False
    if ink_1024["bottom"] > 1012 or ink_tall["bottom"] > 1012:
        print("ERROR: Bottom ink exceeds 1012px!")
        ok = False

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
