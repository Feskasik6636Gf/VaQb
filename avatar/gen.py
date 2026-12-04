O="#1b0c06"
ribs_dome="".join(f'<path d="M{512+i*9} 128 Q{512+i*52} 215 {512+i*80} 305" />' for i in range(-5,6))
ribs_cuff="".join(f'<path d="M{x} 296 L{x} 392"/>' for x in range(290,760,28))
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
<defs>
<linearGradient id="hood" x1="0.1" y1="0" x2="0.9" y2="1"><stop offset="0" stop-color="#ff9a2e"/><stop offset="0.5" stop-color="#ff6a0a"/><stop offset="1" stop-color="#d14a00"/></linearGradient>
<linearGradient id="hat" x1="0.2" y1="0" x2="0.8" y2="1"><stop offset="0" stop-color="#ffa23a"/><stop offset="0.6" stop-color="#ff6d0c"/><stop offset="1" stop-color="#e05400"/></linearGradient>
<linearGradient id="cuff" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffa23a"/><stop offset="1" stop-color="#ee5c05"/></linearGradient>
<radialGradient id="skin" cx="42%" cy="38%" r="75%"><stop offset="0" stop-color="#ffe2c6"/><stop offset="0.6" stop-color="#f8c9a4"/><stop offset="1" stop-color="#e5a479"/></radialGradient>
<linearGradient id="hair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9581c"/><stop offset="1" stop-color="#7c3511"/></linearGradient>
<radialGradient id="iris" cx="50%" cy="30%" r="80%"><stop offset="0" stop-color="#8a4a2a"/><stop offset="0.6" stop-color="#5b2713"/><stop offset="1" stop-color="#2d1208"/></radialGradient>
<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a3510" stop-opacity="0.55"/><stop offset="1" stop-color="#7a3510" stop-opacity="0"/></linearGradient>
<linearGradient id="slv" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a83a00" stop-opacity="0.55"/><stop offset="1" stop-color="#a83a00" stop-opacity="0"/></linearGradient>
<linearGradient id="slv2" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#a83a00" stop-opacity="0.55"/><stop offset="1" stop-color="#a83a00" stop-opacity="0"/></linearGradient>
<clipPath id="headclip"><path d="M512 262C650 262 725 360 725 470C725 585 640 660 512 660C384 660 299 585 299 470C299 360 374 262 512 262Z"/></clipPath>
<clipPath id="cuffclip"><rect x="252" y="290" width="520" height="105" rx="52"/></clipPath>
<clipPath id="domeclip"><path d="M268 340C268 195 380 120 512 120C650 120 756 195 756 340Z"/></clipPath>
<clipPath id="torsoclip"><path d="M180 1024L190 800Q200 730 330 700L400 690Q512 790 624 690L694 700Q824 730 834 800L844 1024Z"/></clipPath>
<clipPath id="eyeL"><ellipse cx="430" cy="560" rx="50" ry="58"/></clipPath>
<clipPath id="eyeR"><ellipse cx="594" cy="560" rx="50" ry="58"/></clipPath>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9" result="b"/><feFlood flood-color="#ff9a1f" flood-opacity="0.8"/><feComposite in2="b" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft"><feGaussianBlur stdDeviation="10"/></filter>
</defs>
<rect width="1024" height="1024" fill="#152462"/>
<g stroke="{O}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">
<!-- back hair -->
<path d="M262 420C262 280 390 215 512 215C640 215 762 280 762 420L776 515Q768 565 742 592L714 535L310 535L282 592Q256 565 248 515Z" fill="url(#hair)"/>
<!-- hood behind neck -->
<path d="M290 720Q320 610 420 640L604 640Q704 610 734 720Q600 790 512 795Q424 790 290 720Z" fill="#d44f00"/>
<!-- neck -->
<rect x="450" y="610" width="124" height="190" fill="#eebb95" stroke="none"/>
<path d="M450 610V700M574 610V700" stroke-width="0"/>
<ellipse cx="512" cy="672" rx="60" ry="26" fill="#c98d68" opacity="0.7" stroke="none"/>
<!-- torso -->
<path d="M180 1024L190 800Q200 730 330 700L400 690Q512 790 624 690L694 700Q824 730 834 800L844 1024Z" fill="url(#hood)"/>
<g stroke="none" clip-path="url(#torsoclip)">
<rect x="170" y="700" width="135" height="330" fill="url(#slv)"/>
<rect x="720" y="700" width="135" height="330" fill="url(#slv2)"/>
</g>
<!-- sleeve creases -->
<path d="M305 795Q282 900 292 1024" fill="none"/>
<path d="M719 795Q742 900 732 1024" fill="none"/>
<path d="M255 800Q290 830 292 890M769 800Q734 830 732 890" fill="none" stroke-width="5"/>
<!-- pocket -->
<path d="M395 925Q512 965 629 925M392 930L368 1024M632 930L656 1024" fill="none" stroke-width="5" stroke="#8a2f00"/>
<!-- collar rim -->
<path d="M366 690Q512 835 658 690L640 672Q512 778 384 672Z" fill="#ec5a06"/>
<!-- drawstrings -->
<path d="M452 750C446 810 450 870 444 925" fill="none" stroke="#fff3df" stroke-width="22"/>
<path d="M572 750C578 810 574 870 580 925" fill="none" stroke="#fff3df" stroke-width="22"/>
<path d="M444 925L443 962M580 925L581 962" fill="none" stroke="#8a8f9a" stroke-width="22"/>
<circle cx="454" cy="748" r="17" fill="#d6dae2"/><circle cx="454" cy="748" r="7" fill="#2a1408" stroke="none"/>
<circle cx="570" cy="748" r="17" fill="#d6dae2"/><circle cx="570" cy="748" r="7" fill="#2a1408" stroke="none"/>
<!-- ears -->
<ellipse cx="298" cy="495" rx="32" ry="44" fill="#f2bb93"/><ellipse cx="298" cy="497" rx="14" ry="24" fill="#e39f78" stroke="none"/>
<ellipse cx="726" cy="495" rx="32" ry="44" fill="#f2bb93"/><ellipse cx="726" cy="497" rx="14" ry="24" fill="#e39f78" stroke="none"/>
<!-- head -->
<path d="M512 262C650 262 725 360 725 470C725 585 640 660 512 660C384 660 299 585 299 470C299 360 374 262 512 262Z" fill="url(#skin)"/>
</g>
<rect x="290" y="380" width="450" height="70" fill="url(#shade)" clip-path="url(#headclip)"/>
<g stroke="none" fill="#ff8a8a" opacity="0.45" clip-path="url(#headclip)"><ellipse cx="372" cy="624" rx="36" ry="20"/><ellipse cx="652" cy="624" rx="36" ry="20"/></g>
<!-- eyes -->
<g>
<ellipse cx="430" cy="560" rx="50" ry="58" fill="#fffaf2"/>
<ellipse cx="594" cy="560" rx="50" ry="58" fill="#fffaf2"/>
<g clip-path="url(#eyeL)"><circle cx="446" cy="565" r="40" fill="url(#iris)"/><circle cx="448" cy="568" r="18" fill="#1a0a05"/></g>
<g clip-path="url(#eyeR)"><circle cx="610" cy="565" r="40" fill="url(#iris)"/><circle cx="612" cy="568" r="18" fill="#1a0a05"/></g>
<circle cx="432" cy="548" r="11" fill="#fff"/><circle cx="462" cy="584" r="5.5" fill="#fff"/>
<circle cx="596" cy="548" r="11" fill="#fff"/><circle cx="626" cy="584" r="5.5" fill="#fff"/>
<g fill="none" stroke="{O}" stroke-linecap="round">
<path d="M378 548Q392 500 430 500Q470 502 482 540" stroke-width="10"/>
<path d="M542 540Q556 502 596 500Q636 500 646 548" stroke-width="10"/>
<path d="M378 548L368 540M646 548L656 540" stroke-width="8"/>

</g></g>
<!-- nose mouth -->
<g fill="none" stroke-linecap="round">
<path d="M510 592Q518 602 508 606" stroke="#b87550" stroke-width="5"/>
<path d="M468 628Q512 654 562 624" stroke="{O}" stroke-width="7"/>
<path d="M562 624L572 616M468 628L458 620" stroke="{O}" stroke-width="5"/>
</g>
<g stroke="#e86a6a" stroke-width="5" stroke-linecap="round" opacity="0.85"><path d="M350 620l9 -13M368 625l9 -13M386 626l9 -13M628 626l9 -13M646 625l9 -13M664 620l9 -13"/></g>
<!-- fringe -->
<g stroke="{O}" stroke-width="7" stroke-linejoin="round">
<path d="M272 372L266 470Q284 462 300 438L296 512Q330 498 350 452L372 506Q400 480 416 440L450 506Q478 486 488 440L530 502Q556 476 562 440L600 508Q636 486 642 440L678 498Q702 478 708 440L744 482Q754 468 758 436L756 372Z" fill="url(#hair)"/>
</g>
<g fill="none" stroke="#d98a45" stroke-width="5" stroke-linecap="round" opacity="0.8">
<path d="M326 410Q336 450 322 490M410 408Q424 446 408 474M500 406Q512 440 500 470M590 408Q604 442 592 476M672 408Q684 440 670 470"/></g>
<!-- brows -->
<g fill="none" stroke="#4d200d" stroke-width="12" stroke-linecap="round">
<path d="M382 492Q430 476 478 492"/><path d="M548 478Q598 448 646 470"/></g>
<!-- beanie -->
<g stroke="{O}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">
<path d="M268 340C268 195 380 120 512 120C650 120 756 195 756 340Z" fill="url(#hat)"/>
<g clip-path="url(#domeclip)" fill="none" stroke="#b64300" stroke-width="5" opacity="0.4">{ribs_dome}</g>
<rect x="252" y="290" width="520" height="105" rx="52" fill="url(#cuff)"/>
<g clip-path="url(#cuffclip)" stroke="#b64300" stroke-width="6" opacity="0.4">{ribs_cuff}</g>
<path d="M290 312Q512 292 734 312" fill="none" stroke="#ffc27a" stroke-width="6" opacity="0.6"/>
</g>
<!-- bubble -->
<g filter="url(#glow)"><circle cx="790" cy="248" r="88" fill="#11102b"/><path d="M730 300L690 352L752 322Z" fill="#11102b"/></g>
<text x="790" y="285" font-family="DejaVu Sans, Arial, sans-serif" font-size="130" font-weight="900" text-anchor="middle" fill="#ffb21e">?</text>
<g stroke="#ff8a1f" stroke-width="9" stroke-linecap="round"><path d="M850 365l22 22M888 345l28 14M905 305l30 6"/></g>
</svg>'''
open('avatar3.svg','w').write(svg)
