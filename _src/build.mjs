// Builds index.html (French), en/index.html and sitemap.xml from page.html.
// Run after every edit:  node _src/build.mjs
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {plants} from './plants.mjs';
const here=new URL('.',import.meta.url),out=new URL('../',here),src=readFileSync(new URL('page.html',here),'utf8');
const site='https://avocam.alexabena.space',today=new Date().toLocaleDateString('sv');
const T={
 fr:{root:'',url:site+'/',locale:'fr_CM',altlocale:'en_CM',
  title:'Avocatiers greffés Hass et Fuerte au Cameroun | Avocam, Dschang',
  description:"Pépinière Avocam à Bafou, près de Dschang : plants d'avocatier greffés Hass et Fuerte, agrumes, manguiers. Création de vergers et conseil gratuit.",
  ogalt:'Avocam, la maison des avocats du pays'},
 en:{root:'../',url:site+'/en/',locale:'en_CM',altlocale:'fr_CM',
  title:'Grafted Avocado Trees in Cameroon, Hass & Fuerte | Avocam',
  description:'Avocam nursery in Bafou, near Dschang, West Cameroon: grafted Hass and Fuerte avocado trees, citrus and mango. Orchard setup and free technical advice.',
  ogalt:"Avocam, the home of Cameroon's avocados"}};
const faq=[
 ["Où acheter des plants d'avocatier greffés au Cameroun ?","À la pépinière Avocam, au village Bafou (Nkong-Ni), dans la Menoua, près de Dschang. Appelez ou écrivez avant de venir, pour vérifier les variétés disponibles.",
  "Where can I buy grafted avocado trees in Cameroon?","At the Avocam nursery in Bafou village (Nkong-Ni), Menoua, near Dschang. Call or write before you come, to check which varieties are available."],
 ["Quel est le prix d'un plant d'avocatier greffé ?","Il dépend de la variété, de la taille du plant et de la quantité. Envoyez votre liste sur WhatsApp au +237 696 144 135 pour recevoir le prix du moment.",
  "How much does a grafted avocado tree cost?","It depends on the variety, the size of the plant and the quantity. Send your list on WhatsApp to +237 696 144 135 for the current price."],
 ["Hass ou Fuerte : quel avocatier planter ?","Le Hass est riche en huile et recherché sur le marché. Le Fuerte fleurit en complément : en planter parmi les Hass favorise la pollinisation. Nous choisissons avec vous selon votre terrain.",
  "Hass or Fuerte: which avocado should I plant?","Hass is rich in oil and sought after on the market. Fuerte flowers in a complementary pattern, so planting some among your Hass trees helps pollination. We choose with you, based on your land."],
 ["Combien d'avocatiers planter par hectare ?","En carré, comptez environ 277 arbres à 6 × 6 m, 204 à 7 × 7 m, 156 à 8 × 8 m et 100 à 10 × 10 m. L'écart dépend de la variété, du sol et de la pente.",
  "How many avocado trees per hectare?","In a square layout, about 277 trees at 6 × 6 m, 204 at 7 × 7 m, 156 at 8 × 8 m and 100 at 10 × 10 m. Spacing depends on variety, soil and slope."],
 ["Au bout de combien de temps un avocatier greffé donne-t-il des fruits ?","Souvent 2 à 3 ans après la plantation, selon la variété et l'entretien.",
  "How long before a grafted avocado tree bears fruit?","Often 2 to 3 years after planting, depending on the variety and care."],
 ["Vendez-vous de l'huile d'avocat ?","Oui. Nous extrayons et vendons une huile d'avocat 100 % pure, alimentaire et cosmétique. Demandez le prix et les formats sur WhatsApp.",
  "Do you sell avocado oil?","Yes. We extract and sell 100% pure avocado oil, for cooking and for skin care. Ask for prices and sizes on WhatsApp."]];
const videos=[
 ['b9a0-6osSz0','ludovic-zebaze-culture-avocat-1280','2026-09-01T06:38:36-07:00','PT16M0S',"La culture de l'avocat au Cameroun, avec Ludovic Zebaze",'Growing avocados in Cameroon, with Ludovic Zebaze',"L'ingénieur agronome Ludovic Zebaze parle de la culture de l'avocat, sur la chaîne Kana Evariste.",'Agricultural engineer Ludovic Zebaze talks about avocado growing, on the Kana Evariste channel.'],
 ['mD-blydGAzQ','travail-pepiniere-avocam-540','2026-01-07T13:08:07-08:00','PT1M14S','Au travail à la pépinière Avocam','At work in the Avocam nursery',"Raccordement de tuyaux au bord des jeunes avocatiers, à la pépinière Avocam.",'Fitting pipes beside the young avocado trees at the Avocam nursery.'],
 ['9zEHvAe9g4M','sacs-avocats-recolte-540','2025-12-31T11:17:47-08:00','PT57S',"Des sacs pleins d'avocats",'Sacks full of avocados',"Des sacs d'avocats empilés au bord de la piste, filmés par Avocam.",'Sacks of avocados stacked by the road, filmed by Avocam.']];
const esc=s=>s.replace(/&(?!\w+;)/g,'&amp;').replace(/"/g,'&quot;');
const nb=s=>s.replace(/ ([:?!%])/g,'\u00a0$1');
for(const q of faq)q.forEach((s,i)=>q[i]=s.replace(/(\d+) × (\d+) m/g,'$1\u00a0×\u00a0$2\u00a0m'));

function jsonld(L){
 const t=(f,e)=>L==='fr'?f:e,me=site+'/#avocam',he=site+'/#ludovic-zebaze',page=T[L].url;
 const svc=(f,e)=>({'@type':'Offer',itemOffered:{'@type':'Service',name:t(f,e),provider:{'@id':me},areaServed:t('Cameroun','Cameroon')}});
 return{'@context':'https://schema.org','@graph':[
  {'@type':'GardenStore','@id':me,name:'Avocam',slogan:'La maison des avocats du pays',url:site+'/',description:T[L].description,
   logo:site+'/assets/images/avocam-logo.png',image:[site+'/assets/images/avocats-hass-sur-arbre-720.webp',site+'/assets/images/pepiniere-avocatiers-bafou-900.webp',`${site}/assets/images/avocam-partage-${L}.jpg`],
   telephone:'+237696144135',email:'avocam237@gmail.com',
   contactPoint:['+237696144135','+237680363645'].map(telephone=>({'@type':'ContactPoint',telephone,contactType:'sales',areaServed:'CM',availableLanguage:['fr','en']})),
   address:{'@type':'PostalAddress',streetAddress:'Village Bafou, Nkong-Ni',addressLocality:'Dschang',addressRegion:t('Ouest','West'),addressCountry:'CM'},
   areaServed:[{'@type':'AdministrativeArea',name:'Menoua'},{'@type':'Country',name:t('Cameroun','Cameroon')}],
   knowsAbout:t(["avocatier greffé","avocat Hass","avocat Fuerte","greffage","gestion de verger","huile d'avocat"],['grafted avocado trees','Hass avocado','Fuerte avocado','grafting','orchard management','avocado oil']),
   hasOfferCatalog:{'@type':'OfferCatalog',name:t('Plants fruitiers','Fruit tree plants'),itemListElement:plants.map(p=>p[L])},
   makesOffer:[svc('Création de vergers','Orchard creation'),svc('Entretien et suivi de vergers','Orchard upkeep and monitoring'),svc('Analyse du sol et choix des variétés','Soil testing and choice of varieties')],
   sameAs:['https://facebook.com/AvocamOfficial','https://www.youtube.com/@Avocam-j3k']},
  {'@type':'Person','@id':he,name:'Ludovic Zebaze',jobTitle:t('Ingénieur agronome','Agricultural engineer'),worksFor:{'@id':me}},
  {'@type':'WebSite','@id':site+'/#site',url:site+'/',name:'Avocam',publisher:{'@id':me},inLanguage:['fr','en']},
  {'@type':'WebPage','@id':page+'#page',url:page,name:T[L].title,description:T[L].description,inLanguage:L,isPartOf:{'@id':site+'/#site'},about:{'@id':me},dateModified:today,primaryImageOfPage:`${site}/assets/images/avocam-partage-${L}.jpg`},
  {'@type':'FAQPage','@id':page+'#questions',inLanguage:L,isPartOf:{'@id':page+'#page'},mainEntity:faq.map(q=>({'@type':'Question',name:t(q[0],q[2]),acceptedAnswer:{'@type':'Answer',text:t(q[1],q[3])}}))},
  ...videos.map(([id,img,uploadDate,duration,nf,ne,df,de])=>({'@type':'VideoObject',name:t(nf,ne),description:t(df,de),thumbnailUrl:`${site}/assets/images/${img}.webp`,uploadDate,duration,inLanguage:'fr',embedUrl:'https://www.youtube.com/embed/'+id,url:'https://www.youtube.com/watch?v='+id}))]};
}
function tiles(L){
 const t=(f,e)=>L==='fr'?f:e,I=`${T[L].root}assets/images/avocats-hass-sur-arbre`;
 return plants.map(p=>{
  const short=p.h?(Array.isArray(p.h)?t(...p.h):p.h):'';
  const title=p.h?`<h3><small>${t('Avocatier','Avocado')}</small> ${short}</h3>`:`<h3>${p[L]}</h3>`;
  const text=p.big?`<p>${t(p.dfr,p.den)}</p>`:'';
  const btn=`<button type="button" data-n="${p[L]}" aria-pressed="false" aria-label="${t('Ajouter à ma liste : ','Add to my list: ')}${p[L]}"></button>`;
  return p.photo
   ?`\n  <article class="tile big hass" style="--c:${p.c}"><img src="${I}-480.webp" srcset="${I}-480.webp 480w, ${I}-720.webp 720w" sizes="(max-width:640px) 92vw, 300px" width="720" height="702" loading="lazy" alt="${t("Avocats Hass sur l'arbre, peau verte et rugueuse",'Hass avocados on the tree, with green pebbled skin')}"><div>${title}${text}</div>${btn}</article>`
   :`\n  <article class="tile${p.big?' big':''}" style="--c:${p.c}"><img class="pic" src="${T[L].root}assets/images/${p.img}-560.webp" width="560" height="${p.big?560:448}" loading="lazy" alt="${p.alt[L]}">${title}${text}${btn}</article>`}).join('')+'\n ';
}
for(const L of['fr','en']){
 const c=T[L],v={...c,site,lang:L,curfr:L==='fr'?' aria-current="page"':'',curen:L==='en'?' aria-current="page"':'',
  title:esc(c.title),description:esc(c.description),plants:tiles(L),
  faq:faq.map(q=>`\n  <div><h3>${L==='fr'?q[0]:q[2]}</h3><p>${L==='fr'?q[1]:q[3]}</p></div>`).join('')+'\n ',
  jsonld:JSON.stringify(jsonld(L)).replace(/</g,'\\u003c')};
 let h=src
  .replace(/<(\w+)([^<>]*?) data-en="([^"]*)"([^<>]*)>([^<]*)</g,(_,tag,a,en,b,fr)=>`<${tag}${a}${b}>${L==='fr'?fr:en}<`)
  .replace(/\{\{([^{}|]+)\|\|([^{}]+)\}\}/g,(_,f,e)=>L==='fr'?f:e)
  .replace(/\{\{(\w+)\}\}/g,(m,k)=>{if(!(k in v))throw Error('Unknown '+m);return v[k]});
 if(L==='fr')h=h.replace(/(<body>)([\s\S]*?)(<script>)/,(_,a,b,s)=>a+b.replace(/>([^<]+)</g,(m,x)=>'>'+nb(x)+'<')+s);
 if(/data-en=|\{\{/.test(h))throw Error('Untranslated text left in '+L);
 h=h.replace('<!DOCTYPE html>\n','<!DOCTYPE html>\n<!-- Generated by _src/build.mjs: edit _src/page.html, not this file -->\n');
 if(L==='en')mkdirSync(new URL('en/',out),{recursive:true});
 writeFileSync(new URL(L==='fr'?'index.html':'en/index.html',out),h);
}
const alt=`<xhtml:link rel="alternate" hreflang="fr" href="${site}/"/><xhtml:link rel="alternate" hreflang="en" href="${site}/en/"/><xhtml:link rel="alternate" hreflang="x-default" href="${site}/"/>`;
const imgs=[...plants.filter(p=>p.img).map(p=>p.img+'-560'),'avocat-hass-coupe-860','avocats-hass-sur-arbre-720','pepiniere-avocatiers-bafou-900','ludovic-zebaze-culture-avocat-1280','travail-pepiniere-avocam-540','sacs-avocats-recolte-540'].map(i=>`<image:image><image:loc>${site}/assets/images/${i}.webp</image:loc></image:image>`).join('');
writeFileSync(new URL('sitemap.xml',out),`<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
${['/','/en/'].map(u=>`<url><loc>${site}${u}</loc><lastmod>${today}</lastmod>${alt}${imgs}</url>`).join('\n')}
</urlset>
`);
console.log('Built index.html, en/index.html, sitemap.xml');
