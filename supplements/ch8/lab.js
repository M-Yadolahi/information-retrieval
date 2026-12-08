(() => {
// Guide links from search, resources and other frames should reveal the requested slide.
function revealSlide() {
  const slide = document.getElementById(location.hash.slice(1));
  if (slide?.matches('details.study-slide')) {
    slide.open = true;
    slide.scrollIntoView();
  }
}
window.addEventListener('hashchange', revealSlide);
revealSlide();
const tokens=document.querySelector('#tokens'); tokens.innerHTML='<p>یک واژه را انتخاب کن:</p><div dir="ltr" lang="en"></div><p role="status"></p>';
const words='In June the dog likes to chase the cat in the barn'.split(' ');
for(const [i,w] of words.entries()){const b=document.createElement('button');b.textContent=w+(i===1?',':i===11?'.':'');b.setAttribute('aria-pressed','false');tokens.querySelector('div').append(b);b.onclick=()=>{const buttons=[...tokens.querySelectorAll('button')];buttons.forEach((x,j)=>x.setAttribute('aria-pressed',String(words[j].toLowerCase()===w.toLowerCase())));tokens.lastChild.textContent=`تعداد رخدادهای ${w.toLowerCase()}: ${buttons.filter(x=>x.matches('[aria-pressed=true]')).length.toLocaleString('fa')}`;};}
const s=document.querySelector('#sound-lab');s.innerHTML='<label>نام خانوادگی با حروف لاتین: <input dir="ltr" value="HERMAN" maxlength="60" autocomplete="off"></label><p role="status" dir="ltr"></p>';
const input=s.querySelector('input');function sound(){const w=input.value.trim();if(!/^[a-z]+$/i.test(w)){s.lastChild.textContent='فقط حروف لاتین A تا Z وارد کن.';return;}const name=w.toUpperCase(),digits=[...name.slice(1)].map(x=>['AEIOUHWY','BFPV','CGJKQSXZ','DT','L','MN','R'].findIndex(group=>group.includes(x))).join('');const merged=digits.replace(/(\d)\1+/g,'$1'),tail=merged.replace(/0/g,'');s.lastChild.textContent=`${name} → ${digits||'∅'} → ${merged||'∅'} → ${tail||'∅'} → ${name[0]+tail.padEnd(3,'0').slice(0,3)}`;}input.oninput=sound;sound();
})();
