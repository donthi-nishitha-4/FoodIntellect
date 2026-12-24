(function () {
    if (document.querySelector(".fi-backdrop")) return;

    const backdrop = document.createElement("div");
    backdrop.className = "fi-backdrop";
    backdrop.setAttribute("aria-hidden", "true");
    backdrop.innerHTML = `
        <svg class="fi-backdrop-svg" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="fiWaveDark" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#14533d" />
                    <stop offset="100%" stop-color="#1b6b4f" />
                </linearGradient>
                <linearGradient id="fiGoldLine" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stop-color="#e5b84b" stop-opacity="0.95" />
                    <stop offset="100%" stop-color="#d99b26" stop-opacity="0.35" />
                </linearGradient>
                <linearGradient id="fiSoftMint" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#1b6b4f" stop-opacity="0.14" />
                    <stop offset="100%" stop-color="#2d8a68" stop-opacity="0.06" />
                </linearGradient>
                <filter id="fiCardShadow" x="-20%" y="-20%" width="140%" height="140%">
                    <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#1b2420" flood-opacity="0.08" />
                </filter>
            </defs>

            <!-- Soft ambient background hills -->
            <path d="M0,740 Q260,640 520,760 T1040,770 L1040,900 L0,900 Z" fill="#1b6b4f" fill-opacity="0.04" />
            <path d="M980,0 Q1120,180 1440,260 L1440,0 Z" fill="#1b6b4f" fill-opacity="0.045" />

            <!-- Top-left botanical wave + gold trim -->
            <g class="fi-anim-wave-tl">
                <path d="M0,0 L390,0 C310,65 180,145 0,175 Z" fill="url(#fiWaveDark)" />
                <path d="M0,182 C175,152 315,72 415,0" fill="none" stroke="url(#fiGoldLine)" stroke-width="4" stroke-linecap="round" />
            </g>

            <!-- Bottom-right botanical wave + gold trim -->
            <g class="fi-anim-wave-br">
                <path d="M840,900 C980,825 1210,775 1440,720 L1440,900 Z" fill="url(#fiWaveDark)" />
                <path d="M810,900 C965,815 1190,765 1440,708" fill="none" stroke="url(#fiGoldLine)" stroke-width="4" stroke-linecap="round" />
            </g>

            <!-- Left: Barcode Magnifier -->
            <g transform="translate(155, 420)">
                <g class="fi-anim-barcode">
                    <circle cx="0" cy="0" r="105" fill="#ffffff" fill-opacity="0.45" stroke="#1b6b4f" stroke-opacity="0.16" stroke-width="14" />
                    <line x1="76" y1="76" x2="145" y2="145" stroke="#1b6b4f" stroke-opacity="0.18" stroke-width="22" stroke-linecap="round" />
                    <path d="M-56,-34 L-56,-46 L-44,-46 M44,-46 L56,-46 L56,-34 M-56,34 L-56,46 L-44,46 M44,46 L56,46 L56,34" fill="none" stroke="#1b6b4f" stroke-opacity="0.28" stroke-width="4" stroke-linecap="round" />
                    <g fill="#1b6b4f" fill-opacity="0.18">
                        <rect x="-42" y="-26" width="5" height="52" rx="1.5" />
                        <rect x="-32" y="-26" width="3" height="52" rx="1" />
                        <rect x="-24" y="-26" width="7" height="52" rx="1.5" />
                        <rect x="-12" y="-26" width="4" height="52" rx="1" />
                        <rect x="-3" y="-26" width="8" height="52" rx="1.5" />
                        <rect x="10" y="-26" width="4" height="52" rx="1" />
                        <rect x="19" y="-26" width="6" height="52" rx="1.5" />
                        <rect x="30" y="-26" width="3" height="52" rx="1" />
                        <rect x="37" y="-26" width="5" height="52" rx="1.5" />
                    </g>
                </g>
            </g>

            <!-- Right: Apple silhouette + orbit ring -->
            <g transform="translate(1255, 505)">
                <g class="fi-anim-apple">
                    <circle cx="-18" cy="-42" r="142" fill="none" stroke="#1b6b4f" stroke-opacity="0.14" stroke-width="2" />
                    <path d="M0,-62 C-28,-74 -72,-62 -76,-12 C-80,42 -42,96 -12,96 C-2,96 4,90 10,90 C16,90 24,96 34,96 C64,96 96,42 92,-12 C88,-62 42,-74 14,-62 C9,-60 5,-60 0,-62 Z" fill="url(#fiSoftMint)" />
                    <path d="M6,-66 C8,-86 18,-98 28,-104" fill="none" stroke="#1b6b4f" stroke-opacity="0.28" stroke-width="5" stroke-linecap="round" />
                    <path d="M12,-74 C18,-108 54,-118 70,-98 C54,-76 26,-70 12,-74 Z" fill="#1b6b4f" fill-opacity="0.2" />
                </g>
            </g>

            <!-- Right: Shield Safety Badge -->
            <g transform="translate(1135, 315)">
                <g class="fi-anim-shield" filter="url(#fiCardShadow)">
                    <rect x="-42" y="-42" width="84" height="84" rx="18" fill="#ffffff" fill-opacity="0.92" stroke="#e4dfd5" stroke-width="1.5" />
                    <path d="M0,-24 L22,-15 L22,4 C22,18 11,27 0,31 C-11,27 -22,18 -22,4 L-22,-15 Z" fill="#1b6b4f" fill-opacity="0.65" />
                    <path d="M-8,2 L-2,8 L10,-5" fill="none" stroke="#ffffff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" />
                </g>
            </g>

            <!-- Right: Nutrition Chart Card -->
            <g transform="translate(1325, 225)">
                <g class="fi-anim-chart" filter="url(#fiCardShadow)">
                    <rect x="-44" y="-44" width="88" height="88" rx="18" fill="#ffffff" fill-opacity="0.92" stroke="#e4dfd5" stroke-width="1.5" />
                    <g fill="#1b6b4f" fill-opacity="0.58">
                        <rect x="-24" y="8" width="9" height="18" rx="2.5" />
                        <rect x="-10" y="-2" width="9" height="28" rx="2.5" />
                        <rect x="4" y="-12" width="9" height="38" rx="2.5" />
                        <rect x="18" y="-20" width="9" height="46" rx="2.5" />
                    </g>
                    <path d="M16,-24 C18,-33 27,-36 31,-29 C27,-22 20,-21 16,-24 Z" fill="#1b6b4f" fill-opacity="0.55" />
                </g>
            </g>

            <!-- Right: Ingredient Info Card -->
            <g transform="translate(1365, 515)">
                <g class="fi-anim-info" filter="url(#fiCardShadow)">
                    <rect x="-42" y="-42" width="84" height="84" rx="18" fill="#ffffff" fill-opacity="0.92" stroke="#e4dfd5" stroke-width="1.5" />
                    <g stroke="#1b6b4f" stroke-opacity="0.32" stroke-width="5" stroke-linecap="round">
                        <line x1="-22" y1="-18" x2="18" y2="-18" />
                        <line x1="-22" y1="-2" x2="14" y2="-2" />
                        <line x1="-22" y1="14" x2="4" y2="14" />
                    </g>
                    <circle cx="20" cy="18" r="11" fill="#1b6b4f" fill-opacity="0.68" />
                    <text x="20" y="22.5" text-anchor="middle" fill="#ffffff" font-family="sans-serif" font-size="13" font-weight="700">i</text>
                </g>
            </g>

            <!-- Drifting Leaves -->
            <g transform="translate(315, 130) rotate(-20)">
                <g class="fi-anim-leaf-1">
                    <path d="M0,0 C12,-24 42,-28 54,-10 C42,10 14,14 0,0 Z" fill="#1b6b4f" fill-opacity="0.32" />
                </g>
            </g>
            <g transform="translate(120, 740) rotate(18)">
                <g class="fi-anim-leaf-2">
                    <path d="M0,0 C24,-42 84,-48 108,-16 C84,18 28,24 0,0 Z" fill="#1b6b4f" fill-opacity="0.1" />
                </g>
            </g>
            <g transform="translate(1095, 570) rotate(32)">
                <g class="fi-anim-leaf-3">
                    <path d="M0,0 C10,-20 34,-24 44,-8 C34,8 12,12 0,0 Z" fill="#1b6b4f" fill-opacity="0.3" />
                </g>
            </g>
            <g transform="translate(1150, 765) rotate(-15)">
                <g class="fi-anim-leaf-4">
                    <path d="M0,0 C8,-16 28,-18 36,-6 C28,6 10,9 0,0 Z" fill="#1b6b4f" fill-opacity="0.25" />
                </g>
            </g>
        </svg>
    `;

    document.body.insertBefore(backdrop, document.body.firstChild);
})();
