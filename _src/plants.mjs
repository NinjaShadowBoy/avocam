// Fruit drawings (cut open, like the logo) and plant texts in both languages
const half=(skin,rim,flesh,sx=1)=>`<g transform="translate(${60-34*sx} -7) scale(${.17*sx} .225)"><use href="#pear" fill="${skin}"/><use href="#pear" fill="${rim}" transform="translate(16 26) scale(.92)"/><use href="#pear" fill="${flesh}" transform="translate(30 48) scale(.85)"/></g><circle cx="60" cy="83" r="16" fill="url(#gp)"/>`;
const wheel=(skin,flesh)=>`<circle cx="60" cy="62" r="52" fill="${skin}"/><circle cx="60" cy="62" r="45" fill="#fff6d8"/>${[...Array(8)].map((_,i)=>`<path transform="rotate(${i*45} 60 62)" d="M60 55 50 29Q60 20 70 29Z" fill="${flesh}" stroke="${flesh}" stroke-width="3" stroke-linejoin="round"/>`).join('')}`;
const leaf='<path d="M62 18C68 4 84 0 100 4 96 18 80 26 62 18Z" fill="#009347"/><path d="M60 26C60 16 56 10 50 6" stroke="#7e441d" stroke-width="5" stroke-linecap="round" fill="none"/>';
const banana=(a,b,n)=>[...Array(n)].map((_,i)=>`<path transform="rotate(${i*17-14} 62 14)" d="M56 12C44 46 48 84 84 108c8 4 14-4 8-10C70 80 66 48 70 12Z" fill="${i%2?b:a}"/>`).join('')+'<path d="M52 4h22v14H52Z" fill="#6b3714"/>';
export const plants=[
 {id:'hass',fr:'Avocatier Hass',en:'Hass avocado',c:'#1f4a26',big:1,photo:1,h:'Hass',
  dfr:"Fruits dès 2 ans après la plantation, souvent. Riche en huile, recherché sur le marché. Sa peau rugueuse noircit à maturité.",den:"Often bears from 2 years after planting. Rich in oil and sought after on the market. Its pebbled skin turns black when ripe."},
 {id:'fuerte',fr:'Avocatier Fuerte',en:'Fuerte avocado',c:'#c9e07f',big:1,h:'Fuerte',s:half('#3f7d35','#8fc04d','url(#gf)'),
  dfr:"Peau lisse qui reste verte. Sa floraison complète celle du Hass et aide à la pollinisation.",den:"Smooth skin that stays green. Its flowering complements Hass and helps pollination."},
 {id:'elite',fr:'Avocatier élite locale',en:'Local elite avocado',c:'#f3dc6b',big:1,h:['Élites locales','Local elites'],s:half('#2c5e2b','#a5c94f','#f8efa0',1.22),
  dfr:"Nos sélections du pays, choisies parmi les meilleurs arbres.",den:"Our home-grown selections, chosen from the best trees."},
 {id:'orange',fr:'Oranger',en:'Orange',c:'#ffcf85',s:wheel('#ee7d16','#fb9f33')},
 {id:'citron',fr:'Citronnier',en:'Lemon',c:'#fbf08a',s:wheel('#e8c50f','#f7e04a')},
 {id:'mangue',fr:'Manguier',en:'Mango',c:'#ffd9a8',s:leaf+'<path d="M60 24C96 20 116 54 104 86S52 122 28 98 20 30 60 24Z" fill="#f2a11d"/><path d="M60 24C96 20 116 54 104 86 92 60 82 40 60 24Z" fill="#d9482b"/><path d="M34 58c-6 12-4 24 2 32" stroke="#fbd06a" stroke-width="7" stroke-linecap="round" fill="none"/>'},
 {id:'pomme',fr:'Pommier',en:'Apple',c:'#f9c9b8',s:leaf+'<path d="M60 32C42 18 12 28 14 64c2 32 26 54 46 46 20 8 44-14 46-46 2-36-28-46-46-32Z" fill="#c92f2b"/><path d="M60 40C46 30 24 36 25 64c1 26 20 42 35 36 15 6 34-10 35-36 1-28-21-34-35-24Z" fill="#fff3d3"/><path d="M52 70c-6-10-2-16 2-18 4 6 4 12-2 18Zm16 0c6-10 2-16-2-18-4 6-4 12 2 18Z" fill="#6b3714"/>'},
 {id:'corossol',fr:'Corossolier',en:'Soursop',c:'#bfe3b0',s:leaf+`<path d="M60 24C94 16 114 48 98 80 88 102 72 116 58 114 34 110 12 82 16 54 19 32 40 22 60 24Z" fill="#2f7a3a"/>${[[36,46],[56,40],[78,42],[92,58],[28,66],[48,62],[70,62],[84,78],[42,84],[62,84],[56,102],[74,98]].map(([x,y])=>`<path d="M${x-5} ${y+3}q5-1 6-10 2 7 5 10Z" fill="#a9d66b"/>`).join('')}`},
 {id:'sapotille',fr:'Sapotillier',en:'Sapodilla',c:'#ecc8a0',s:'<circle cx="60" cy="62" r="50" fill="#8a5a33"/><circle cx="60" cy="62" r="43" fill="#d98f4e"/><circle cx="60" cy="62" r="24" fill="#e8ab6c"/>'+[0,72,144,216,288].map(r=>`<ellipse transform="rotate(${r} 60 62)" cx="60" cy="42" rx="5" ry="11" fill="#2b170b"/>`).join('')},
 {id:'banane',fr:'Bananier (PIF)',en:'Banana (PIF)',c:'#fff0a3',s:banana('#f6c91c','#e3ae0c',3)},
 {id:'plantain',fr:'Plantain (PIF)',en:'Plantain (PIF)',c:'#d5e596',s:banana('#7fb03a','#5d9130',3)}
];