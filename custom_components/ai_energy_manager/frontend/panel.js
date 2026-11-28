class AemPanel extends HTMLElement {
  constructor(){super();this.attachShadow({mode:"open"});}
  set panel(v){this._panel=v;this.render();}
  set hass(v){this._hass=v;this.render();}
  connectedCallback(){this.render();}
  render(){
    if(!this._hass || !this.shadowRoot)return;
    const h=this._hass, s=h.states["sensor.ai_energy_manager"], a=s?.attributes||{}, sensors=this._panel?.config?.sensors||{};
    const esc=v=>String(v??"—").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
    const labels={grid_import:"Netafname",grid_export:"Teruglevering",grid_power:"Netvermogen",solar:"Zonnepanelen",gas:"Gas",jacuzzi_temperature:"Jacuzzi temperatuur",jacuzzi_power:"Jacuzzi vermogen",washer_power:"Wasmachine",airco_power:"Airco",plug_power:"Slimme stekkers",outdoor_temperature:"Buitentemperatuur",price:"Energieprijs"};
    const cards=Object.entries(labels).map(([k,label])=>{const x=h.states[sensors[k]];return '<article><small>'+esc(label)+'</small><strong>'+esc(x?.state??"Niet ingesteld")+'</strong><span>'+esc(x?.attributes?.unit_of_measurement??"")+'</span></article>';}).join("");
    const proposals=(Array.isArray(a.voorstellen)?a.voorstellen:[]).map(p=>'<article><b>'+esc(p.title)+'</b><p>'+esc(p.reason)+'</p></article>').join("");
    this.shadowRoot.innerHTML=`<style>
    :host{display:block;color:var(--primary-text-color);background:var(--primary-background-color);min-height:100vh;font-family:var(--paper-font-body1_-_font-family,Roboto,sans-serif)}
    header{display:flex;align-items:center;gap:12px;padding:12px 20px;background:var(--app-header-background-color,var(--primary-color));color:var(--app-header-text-color,white)}
    main{max-width:1200px;margin:auto;padding:20px} h1{font-size:25px;margin:0} h2{font-size:19px;margin:24px 0 12px}
    .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
    article{background:var(--card-background-color);border:1px solid var(--divider-color);border-radius:16px;padding:16px;box-shadow:0 2px 6px #0000000c;overflow-wrap:anywhere}
    small,span{display:block;color:var(--secondary-text-color)} strong{display:block;font-size:23px;margin:8px 0 2px} p{line-height:1.55;white-space:pre-wrap;margin:8px 0}
    button{border:0;border-radius:20px;padding:10px 16px;background:var(--primary-color);color:var(--text-primary-color,white);cursor:pointer;font:inherit} button:disabled{opacity:.5;cursor:default}
    .actions{display:flex;gap:8px;flex-wrap:wrap;margin:15px 0}.hero{border-left:4px solid var(--primary-color)}
    </style><header><ha-menu-button></ha-menu-button><h1>AI Energie Manager</h1></header><main>
    <article class="hero"><small>AI energieadviseur · 2.1.0</small><strong>${esc(s?.state??"Integratie niet beschikbaar")}</strong><p>Leverancier: ${esc(a.leverancier)} · Analysebron: ${esc(a.analysebron)}<br>Laatste analyse: ${esc(a.laatste_analyse)} · Meetpunten: ${esc(a.meetpunten??0)} · Openstaande voorstellen: ${esc(a.openstaand??0)}</p><div class="actions">${[1,7,30].map(d=>'<button data-days="'+d+'" '+(this._busy||s?.state==="Analyse bezig"||!s?"disabled":"")+'>'+({1:"Daganalyse",7:"Weekanalyse",30:"Maandanalyse"}[d])+'</button>').join("")}</div><p role="alert">${esc(a.foutmelding??"")}</p><p role="status">${esc(this._message??"")}</p></article>
    <h2>Actuele energiegegevens</h2><section class="grid">${cards}</section>
    <h2>AI-advies</h2><article><p>${esc(a.advies??"Nog geen analyse beschikbaar")}</p></article>
    <h2>Verbeteringsvoorstellen</h2><section class="grid">${proposals||"<article>Nog geen voorstellen.</article>"}</section>
    <p>Goedkeuring van uitvoerbare voorstellen verloopt via de ingestelde telefoonmelding. Er worden geen apparaten vanuit dit dashboard gestart.</p></main>`;
    const menu=this.shadowRoot.querySelector("ha-menu-button");menu.hass=h;menu.narrow=this.narrow;
    this.shadowRoot.querySelectorAll("button[data-days]").forEach(b=>b.onclick=async()=>{if(this._busy)return;this._busy=true;this._message="Analyse aangevraagd…";this.render();try{await h.callService("ai_energy_manager","analyze",{days:Number(b.dataset.days)});this._message="Analyseactie afgerond; controleer de status.";}catch(e){this._message="Analyse kon niet worden gestart.";}finally{this._busy=false;this.render();}});
  }
}
if(!customElements.get("aem-energy-panel"))customElements.define("aem-energy-panel",AemPanel);
