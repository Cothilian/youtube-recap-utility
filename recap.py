import sys, webbrowser
from ui import Tip, shorten, extra, tips, IMPORT, style_dark, attach, dark_titlebar, auto_scrollbar, set_app_icon
import json, csv, re, os, threading, queue, urllib.parse, datetime as dt, tkinter as tk
from tkinter import ttk, filedialog, messagebox
from collections import Counter, defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo
APP=Path(os.getenv('LOCALAPPDATA',str(Path.home())))/'YouTubeRecap'; APP.mkdir(parents=True,exist_ok=True)
PREFIXES=tuple(sorted(("Watched ", "Tittade på ", "Listened to ", "Lyssnade på ", "Regardé ", "A regardé ", "A visionné ", "Visto ", "Has visto ", "Viste ", "Assistiu a ", "Angesehen: ", "Angesehen ", "Gesehen ", "Visualizzato ", "Bekeken: ", "Bekeken ", "Obejrzano ", "Просмотрено ", "視聴済み: ", "시청한 동영상: "),key=len,reverse=True))
AD_MARKERS=("google ads", "annons", "annonce", "anuncio", "werbung", "annunci", "advertentie", "reklam", "реклам", "広告", "광고", "from a google ad", "publicidade")
NONWATCH=("visade ", "besökte ", "enkätfrågor", "viewed ", "visited ", "searched for ", "survey", "liked ", "commented ", "subscribed ")
def clean_title(raw):
    for prefix in PREFIXES:
        if raw.casefold().startswith(prefix.casefold()): return raw[len(prefix):].strip(),True
    if raw.casefold().endswith(' angesehen'): return raw[:-len(' angesehen')].strip(),True
    return raw,False
def is_ad_entry(r):
    return any(any(m in str(d.get('name') or '').casefold() for m in AD_MARKERS) for d in (r.get('details') or []) if isinstance(d,dict))
def video_id(url):
    try:
        p=urllib.parse.urlparse(url or ''); host=p.hostname or ''
        if p.scheme not in ('http','https'): return None
        if host=='youtu.be': v=p.path.strip('/').split('/')[0]
        elif host=='youtube.com' or host.endswith('.youtube.com'):
            v=urllib.parse.parse_qs(p.query).get('v',[''])[0] if p.path=='/watch' else (p.path.split('/')[2] if re.match(r'^/(shorts|live|embed)/',p.path) else '')
        else: return None
        return v if re.fullmatch(r'[A-Za-z0-9_-]{11}',v) else None
    except (ValueError,TypeError,AttributeError): return None
def load(path,zone,include_ads=False,include_ambiguous=False):
    data=json.loads(Path(path).read_text(encoding='utf-8-sig')); rows=[]; stats=Counter()
    if not isinstance(data,list): raise ValueError('Expected a Takeout JSON array')
    for r in data:
        if not isinstance(r,dict): stats['invalid']+=1; continue
        ad=is_ad_entry(r)
        if ad:
            stats['ads']+=1
            if not include_ads: continue
        raw=r.get('title') or ''; v=video_id(r.get('titleUrl'))
        if not isinstance(raw,str) or not v: stats['invalid']+=1; continue
        title,confirmed=clean_title(raw)
        if not confirmed:
            if raw.casefold().startswith(NONWATCH): stats['other']+=1; continue
            stats['ambiguous']+=1
            if not include_ambiguous: continue
        try:
            stamp=dt.datetime.fromisoformat(r['time'].replace('Z','+00:00'))
            if stamp.tzinfo is None: raise ValueError('Missing timezone')
            stamp=stamp.astimezone(zone)
        except (KeyError,ValueError,TypeError,AttributeError): stats['invalid']+=1; continue
        sub=next((x for x in (r.get('subtitles') or []) if isinstance(x,dict) and x.get('name')),{}); name=str(sub.get('name') or ''); channel=str(sub.get('url') or name)
        if not name: stats['missing_channel']+=1
        rows.append((stamp,v,channel,name,title)); stats['imported']+=1
    return sorted(rows),stats
def aggregate(rows,start,end):
    groups={k:Counter() for k in ('channels','videos','months')}; selected=[r for r in rows if start<=r[0].date()<=end]
    names={r[2]:r[3] for r in selected if r[2]}; titles={r[1]:r[4] for r in selected}
    for stamp,v,ch,name,title in selected:
        if ch: groups['channels'][ch,names[ch]]+=1
        groups['videos'][v,titles[v]]+=1
        month=stamp.strftime('%Y-%m'); groups['months'][month,month]+=1
    return groups,selected
# Each locale uses the same ordered set of interface strings.
KEYS='open year start end top search rank views hours coverage channels videos months fetch key export method full adjusted percent ready unknown loaded'.split()
STRINGS={
'en':'Open JSON|Year|From|To|Top|Search|Rank by|Views|Estimated hours|Duration coverage|Channels|Videos|Months|Fetch durations|API key|Export CSV|Method|Full duration|Timestamp adjusted|Percentage|Ready|Unknown|Loaded',
'sv':'Öppna JSON|År|Från|Till|Topp|Sök|Sortera efter|Visningar|Uppskattade timmar|Täckning|Kanaler|Videor|Månader|Hämta längder|API-nyckel|Exportera CSV|Metod|Full längd|Tidsjusterad|Procent|Redo|Okänd|Inläst',
'de':'JSON öffnen|Jahr|Von|Bis|Top|Suche|Sortieren nach|Aufrufe|Geschätzte Stunden|Abdeckung|Kanäle|Videos|Monate|Dauer abrufen|API-Schlüssel|CSV exportieren|Methode|Volle Dauer|Zeitangepasst|Prozent|Bereit|Unbekannt|Geladen',
'nl':'JSON openen|Jaar|Van|Tot|Top|Zoeken|Sorteren op|Weergaven|Geschatte uren|Dekking|Kanalen|Video’s|Maanden|Duur ophalen|API-sleutel|CSV exporteren|Methode|Volledige duur|Tijdgecorrigeerd|Percentage|Gereed|Onbekend|Geladen',
'fr':'Ouvrir JSON|Année|Du|Au|Top|Recherche|Trier par|Vues|Heures estimées|Couverture|Chaînes|Vidéos|Mois|Récupérer les durées|Clé API|Exporter CSV|Méthode|Durée complète|Ajustée au temps|Pourcentage|Prêt|Inconnu|Chargé',
'es':'Abrir JSON|Año|Desde|Hasta|Top|Buscar|Ordenar por|Vistas|Horas estimadas|Cobertura|Canales|Vídeos|Meses|Obtener duraciones|Clave API|Exportar CSV|Método|Duración completa|Ajustada al tiempo|Porcentaje|Listo|Desconocido|Cargado'}
class GUI:
    def __init__(self,root):
        self.root=root; set_app_icon(root); root.title('YouTube Recap Utility 1.0.0'); root.geometry('800x415'); root.minsize(720,340); self.rows=[]; self.q=queue.Queue(); self.busy=False; self.skipped=0; self.include_ads=tk.BooleanVar(value=False); self.include_ambiguous=tk.BooleanVar(value=False)
        self.settings=APP/'settings.json'
        try:
            cfg=json.loads(self.settings.read_text(encoding="utf-8"))
            if not isinstance(cfg,dict): cfg={}
        except Exception: cfg={}
        self.limit=tk.StringVar(value=str(cfg.get('limit',40)));
        if re.fullmatch(r'\d+x\d+(?:[+-]\d+){2}',str(cfg.get('geometry',''))):root.geometry(cfg['geometry'])
        self.lang=tk.StringVar(value=cfg.get('lang') if cfg.get('lang') in STRINGS else 'en'); self.year=tk.StringVar(value=str(dt.date.today().year)); self.start=tk.StringVar(value=self.year.get()+'-01-01'); self.end=tk.StringVar(value=self.year.get()+'-12-31'); self.top=tk.StringVar(value=cfg.get('top','5')); self.zone=tk.StringVar(value=cfg.get('zone','Europe/Stockholm')); self.status=tk.StringVar(); self.kind=tk.StringVar(value='channels'); self.build(); dark_titlebar(root); self.poll_job=root.after(100,self.poll); root.bind('<Destroy>',self.cleanup,add='+'); root.protocol('WM_DELETE_WINDOW',self.close)
    def t(self,k): return dict(zip(KEYS,STRINGS.get(self.lang.get(),STRINGS['en']).split('|'))).get(k,extra(self.lang.get(),k) if k in ('help','limit') else k)
    def build(self):
        if hasattr(self, "main_frame"): self.main_frame.destroy()
        style_dark(self.root); self.translated_widgets=[]
        f=ttk.Frame(self.root,padding=10); self.main_frame=f; f.pack(fill='both',expand=True)
        def line(): r=ttk.Frame(f); r.pack(fill='x',pady=4); return r
        def combo(r,var,vals,width,callback):
            c=ttk.Combobox(r,textvariable=var,values=vals,width=width,state='readonly',exportselection=False); c.set(var.get()); c.pack(side='left',padx=4); c.bind('<<ComboboxSelected>>',lambda e:callback()); attach(c,self.lang.get,next(k for k in ('lang','year','top','kind') if getattr(self,k) is var)); return c
        def translated(widget,key):
            self.translated_widgets.append((widget,key))
            if isinstance(widget,ttk.Button):attach(widget,self.lang.get, "recap" if key=="__recap" else key)
            return widget
        def entry(r,label,var,width,key=None): translated(ttk.Label(r,text=label),key).pack(side='left'); e=ttk.Entry(r,textvariable=var,width=width); e.pack(side='left',padx=4); e.bind('<Return>',lambda e:self.refresh()); attach(e,self.lang.get,key or 'zone'); return e
        r=line(); self.openbtn=translated(ttk.Button(r,text=self.t('open'),command=self.open),'open'); self.openbtn.pack(side='left'); self.language_combo=combo(r,self.lang,list(STRINGS),5,self.change_language); entry(r,'Time zone',self.zone,19); translated(ttk.Button(r,text=self.t('export'),command=self.export),'export').pack(side='right',padx=(6,0)); translated(ttk.Button(r,text=__import__('presentation').labels(self.lang.get())['recap'],command=self.presentation),'__recap').pack(side='right')
        r=line(); attach(ttk.Checkbutton(r,text="Include ads on import",variable=self.include_ads),self.lang.get,"ads").pack(side="left"); attach(ttk.Checkbutton(r,text="Include unconfirmed video records on import",variable=self.include_ambiguous),self.lang.get,"ambiguous").pack(side="left")
        r=line(); translated(ttk.Label(r,text=self.t('year')),'year').pack(side='left'); self.year_combo=combo(r,self.year,sorted({str(x[0].year) for x in self.rows}|{self.year.get()},reverse=True),6,self.change_year); entry(r,self.t('start'),self.start,11,'start'); entry(r,self.t('end'),self.end,11,'end'); translated(ttk.Label(r,text=self.t('top')),'top').pack(side='left',padx=5); combo(r,self.top,['5','10','20','50','100','All'],5,self.refresh)
        r=line(); combo(r,self.kind,['channels','videos','months'],10,self.refresh)
        r=line(); translated(ttk.Label(r,text=self.t('limit')),'limit').pack(side='left'); lim=ttk.Spinbox(r,from_=0,to=200,textvariable=self.limit,width=5,command=self.refresh); lim.pack(side='left'); lim.bind('<KeyRelease>',lambda e:self.schedule_refresh()); attach(lim,self.lang.get,'limit'); translated(ttk.Button(r,text=self.t('help'),command=self.help),'help').pack(side='right');
        self.summary=ttk.Label(f,text=''); self.summary.pack(anchor='w',pady=8); holder=ttk.Frame(f); holder.pack(fill='x'); self.tree=ttk.Treeview(holder,columns=('name','views'),show='headings',height=5); scroll=ttk.Scrollbar(holder,orient='vertical',command=self.tree.yview); self.tree.pack(fill='both',expand=True); auto_scrollbar(self.tree,scroll); self.table_scroll=scroll; self.tree.column('name',width=480); self.tree.column('views',width=100,anchor='e'); ttk.Label(f,textvariable=self.status,wraplength=700).pack(anchor='w'); self.refresh()
        tips(f); self.tree.bind('<Motion>',self.title_hover); self.tree.bind('<Leave>',lambda e:self.rowtip.hide()); self.rowtip=Tip(self.tree,lambda:getattr(self,'hover_title','')); self.hover_row=None
        for var in (self.start,self.end): var.trace_add('write',lambda *_:self.schedule_refresh())
    def title_limit(self):
        try:return max(0,min(200,int(self.limit.get())))
        except ValueError:return 40
    def title_hover(self,e):
        item=self.tree.identify_row(e.y)
        if item==self.hover_row:return
        self.hover_row=item; self.hover_title=self.full_titles.get(item,''); self.rowtip.enter()
    def help(self):
        p=Path(getattr(sys,'_MEIPASS',Path(__file__).parent))/'README.md'
        w=tk.Toplevel(self.root); w.title(self.t('help')); w.geometry('650x500'); dark_titlebar(w); t=tk.Text(w,wrap='word',bg='#252525',fg='#eeeeee',padx=14,pady=12,relief='flat',highlightthickness=0,spacing2=3); scroll=ttk.Scrollbar(w,command=t.yview); scroll.pack(side='right',fill='y'); t.configure(yscrollcommand=scroll.set); t.pack(fill='both',expand=True); t.tag_configure('heading',font=self.root._button_font);
        for line in p.read_text(encoding='utf-8').splitlines():
            t.insert('end',line.removeprefix('## ')+'\n','heading' if line.startswith('## ') else ())
        t.configure(state='disabled')
    def schedule_refresh(self):
        if getattr(self,'refresh_job',None): self.root.after_cancel(self.refresh_job)
        self.refresh_job=self.root.after(250,self.delayed_refresh)
    def delayed_refresh(self):
        self.refresh_job=None; self.refresh()
    def presentation(self):
        from presentation import Presentation
        try: self.dates()
        except ValueError as e: messagebox.showerror("Settings",str(e)); return
        Presentation(self)
    def change_year(self): self.start.set(self.year.get()+'-01-01'); self.end.set(self.year.get()+'-12-31'); self.refresh()
    def open(self):
        if self.busy:return
        p=filedialog.askopenfilename(filetypes=[('JSON','*.json')]);
        if not p:return
        try:
            zone=ZoneInfo(self.zone.get()); ads=self.include_ads.get(); ambiguous=self.include_ambiguous.get()
        except Exception as e: messagebox.showerror('Import',str(e)); return
        self.busy=True; self.openbtn.state(['disabled']); self.status.set('Importing…')
        def worker():
            try: self.q.put(('import_done',load(p,zone,ads,ambiguous)))
            except Exception as e: self.q.put(('import_error',str(e)))
        threading.Thread(target=worker,daemon=True).start()
    def finish_import(self, result):
        self.rows,self.skipped=result
        if self.rows: self.year.set(str(self.rows[-1][0].year))
        self.year_combo.configure(values=sorted({str(x[0].year) for x in self.rows}|{self.year.get()},reverse=True))
        self.change_year()
        self.status.set(f'{self.t("loaded")}: {len(self.rows):,}; ads found: {self.skipped["ads"]:,}; unconfirmed: {self.skipped["ambiguous"]:,}; other/invalid: {self.skipped["other"]+self.skipped["invalid"]:,}; no channel: {self.skipped["missing_channel"]:,}')
    def dates(self):
        a,b=dt.date.fromisoformat(self.start.get()),dt.date.fromisoformat(self.end.get())
        if a>b: raise ValueError('Invalid date range')
        return a,b
    def refresh(self):
        try:a,b=self.dates()
        except ValueError:return
        groups,selected=aggregate(self.rows,a,b); kind=self.kind.get(); self.summary.configure(text=f'{self.t("views")}: {len(selected):,}')
        self.tree.heading('name',text=self.t(kind)); self.tree.heading('views',text=self.t('views'))
        self.display=[(name,count) for (_,name),count in groups[kind].most_common()]
        if self.top.get()!='All':self.display=self.display[:int(self.top.get())]
        self.tree.delete(*self.tree.get_children())
        self.full_titles={}
        for name,count in self.display:
            shown=shorten(name,self.title_limit()); item=self.tree.insert('', 'end',values=(shown,count)); self.full_titles[item]=name if shown!=name else ''
    def poll(self):
        while not self.q.empty():
            kind,value=self.q.get(); self.busy=False; self.openbtn.state(['!disabled'])
            if kind=='import_done': self.finish_import(value)
            elif kind=='import_error': self.status.set(value); messagebox.showerror('Import',value)
        self.poll_job=self.root.after(100,self.poll)
    def export(self):
        p=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')]);
        if p:
            with open(p,'w',encoding='utf-8-sig',newline='') as f:
                w=csv.writer(f); w.writerow([self.t(self.kind.get()),self.t('views')]); w.writerows([(('\''+r[0]) if r[0].startswith(('=','+','-','@','\t','\r')) else r[0],*r[1:]) for r in self.display])
    def save_settings(self):
        try:
            tmp=self.settings.with_suffix('.tmp')
            tmp.write_text(json.dumps({'lang':self.lang.get(),'top':self.top.get(),'zone':self.zone.get(),'limit':self.title_limit(),'geometry':self.root.geometry()}),encoding='utf-8')
            tmp.replace(self.settings)
        except OSError as e:
            messagebox.showwarning('Settings',f'Could not save preferences: {e}')
    def change_language(self):
        self.save_settings()
        if not getattr(self, "language_refresh_pending", False):
            self.language_refresh_pending=True
            self.language_job=self.root.after_idle(self.finish_language_change)
    def finish_language_change(self):
        self.language_job=None
        self.language_refresh_pending=False
        selected=self.lang.get()
        for widget,key in self.translated_widgets:
            if key: widget.configure(text=__import__('presentation').labels(selected)['recap'] if key=='__recap' else self.t(key))
        self.language_combo.set(selected)
        self.language_combo.selection_clear()
        self.refresh()
    def cleanup(self,event):
        if event.widget is not self.root:return
        for name in ('poll_job','refresh_job','language_job'):
            job=getattr(self,name,None)
            if job is not None:
                self.root.after_cancel(job); setattr(self,name,None)
    def close(self):
        self.save_settings()
        self.root.destroy()
if __name__=='__main__': GUI(tk.Tk()); tk.mainloop()
