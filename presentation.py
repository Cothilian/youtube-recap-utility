import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageDraw, ImageFont, ImageTk
import os, textwrap
from ui import Tip, tips, extra, shorten, attach, dark_titlebar
from pathlib import Path

LABELS={
'en':'Recap|Your YouTube Recap|Top 5 Channels|Top 5 channels by estimated hours|Most watched video|Most active month|Daily average|Unique Channels|Unique Videos|Estimated days|Previous|Next|Overview|Slideshow|Fullscreen|Export PNG|Export all|Theme|Hide cards|No data|Unofficial recap|Partial duration coverage|Views per day|Hours per day|Colorful|Dark|Light',
'sv':'Återblick|Din YouTube-återblick|Topp 5 kanaler efter visningar|Topp 5 kanaler efter uppskattade timmar|Mest sedda video|Mest aktiva månad|Dagligt genomsnitt|Unika kanaler|Unika videor|Uppskattade dagar|Föregående|Nästa|Översikt|Bildspel|Helskärm|Exportera PNG|Exportera alla|Tema|Dölj kort|Inga data|Inofficiell återblick|Ofullständig längdtäckning|Visningar per dag|Timmar per dag|Färgglad|Mörk|Ljus',
'de':'Rückblick|Dein YouTube-Rückblick|Top 5 Kanäle nach Aufrufen|Top 5 Kanäle nach geschätzten Stunden|Meistgesehenes Video|Aktivster Monat|Tagesdurchschnitt|Einzigartige Kanäle|Einzigartige Videos|Geschätzte Tage|Zurück|Weiter|Übersicht|Diashow|Vollbild|PNG exportieren|Alle exportieren|Design|Karten ausblenden|Keine Daten|Inoffizieller Rückblick|Unvollständige Dauerabdeckung|Aufrufe pro Tag|Stunden pro Tag|Bunt|Dunkel|Hell',
'nl':'Terugblik|Jouw YouTube-terugblik|Top 5 kanalen op weergaven|Top 5 kanalen op geschatte uren|Meest bekeken video|Actiefste maand|Dagelijks gemiddelde|Unieke kanalen|Unieke video’s|Geschatte dagen|Vorige|Volgende|Overzicht|Diavoorstelling|Volledig scherm|PNG exporteren|Alles exporteren|Thema|Kaarten verbergen|Geen gegevens|Onofficiële terugblik|Onvolledige duurdekking|Weergaven per dag|Uren per dag|Kleurrijk|Donker|Licht',
'fr':'Récapitulatif|Votre récapitulatif YouTube|Top 5 chaînes par vues|Top 5 chaînes par heures estimées|Vidéo la plus regardée|Mois le plus actif|Moyenne quotidienne|Chaînes uniques|Vidéos uniques|Jours estimés|Précédent|Suivant|Aperçu|Diaporama|Plein écran|Exporter PNG|Tout exporter|Thème|Masquer les cartes|Aucune donnée|Récapitulatif non officiel|Durées partiellement disponibles|Vues par jour|Heures par jour|Coloré|Sombre|Clair',
'es':'Resumen|Tu resumen de YouTube|Top 5 canales por vistas|Top 5 canales por horas estimadas|Vídeo más visto|Mes más activo|Promedio diario|Canales únicos|Vídeos únicos|Días estimados|Anterior|Siguiente|Vista general|Presentación|Pantalla completa|Exportar PNG|Exportar todo|Tema|Ocultar tarjetas|Sin datos|Resumen no oficial|Cobertura de duración parcial|Vistas por día|Horas por día|Colorido|Oscuro|Claro'}
KEYS='recap title topviews tophours video month daily uniquechannels uniquevideos days prev next overview slideshow fullscreen png all theme hide empty unofficial partial perday hoursday colorful dark light'.split()
def labels(lang):
    out=dict(zip(KEYS,LABELS.get(lang,LABELS['en']).split('|'))); out.update(zip('favorite topvideos activity weekday streak streakdays thumbnails consent'.split(),EXTRA.get(lang,EXTRA['en']).split('|')))
    if lang=='en':out['unique_title']='Unique Channels and Videos'
    out['weekdays']={'en':'Monday Tuesday Wednesday Thursday Friday Saturday Sunday','sv':'Måndag Tisdag Onsdag Torsdag Fredag Lördag Söndag','de':'Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag','nl':'Maandag Dinsdag Woensdag Donderdag Vrijdag Zaterdag Zondag','fr':'Lundi Mardi Mercredi Jeudi Vendredi Samedi Dimanche','es':'Lunes Martes Miércoles Jueves Viernes Sábado Domingo'}.get(lang,'Monday Tuesday Wednesday Thursday Friday Saturday Sunday').split(); return out
EXTRA={
'en':'Favorite Channel|Top 5 Videos|Monthly Activity|Favorite Day and Hour|Longest Streak|days|Download thumbnails|Images may send video and channel IDs to YouTube. Continue?',
'sv':'Favoritkanal|Topp 5 videor|Månadsaktivitet|Favoritdag / timme|Längsta visningssvit|dagar|Hämta miniatyrbilder|Bildhämtning kan skicka video- och kanal-ID till YouTube. Fortsätta?',
'de':'Lieblingskanal|Top 5 Videos|Monatsaktivität|Lieblingstag / Stunde|Längste Serie|Tage|Vorschaubilder laden|Video- und Kanal-IDs können an YouTube gesendet werden. Fortfahren?',
'nl':'Favoriet kanaal|Top 5 video’s|Maandactiviteit|Favoriete dag / uur|Langste reeks|dagen|Miniaturen downloaden|Video- en kanaal-ID’s kunnen naar YouTube worden gestuurd. Doorgaan?',
'fr':'Chaîne favorite|Top 5 vidéos|Activité mensuelle|Jour / heure favoris|Plus longue série|jours|Télécharger les miniatures|Les identifiants peuvent être envoyés à YouTube. Continuer ?',
'es':'Canal favorito|Top 5 vídeos|Actividad mensual|Día / hora favoritos|Racha más larga|días|Descargar miniaturas|Los identificadores pueden enviarse a YouTube. ¿Continuar?'}
def make_cards(groups,rows,a,b,t,L):
    from collections import Counter
    import datetime as dt
    n=len(rows); channels=groups['channels']; videos=groups['videos']; months=groups['months']; days=max(1,(b-a).days+1)
    def ranked(group):return [(name,f'{v:,}',id) for (id,name),v in group.most_common(5)]
    ch=ranked(channels); vi=ranked(videos); dates=sorted({r[0].date() for r in rows}); streak=best=0; prev=None
    for day in dates:
        streak=streak+1 if prev and day-prev==dt.timedelta(days=1) else 1; best=max(best,streak); prev=day
    weekdays=Counter(r[0].weekday() for r in rows); hours=Counter(r[0].hour for r in rows)
    daynames=L['weekdays']; favorite=[(daynames[weekdays.most_common(1)[0][0]],str(weekdays.most_common(1)[0][1]),''),(f'{hours.most_common(1)[0][0]:02}:00',str(hours.most_common(1)[0][1]),'')] if rows else []
    return [('intro',L['title'],[(t('views'),f'{n:,}','')],''),('favorite',L['favorite'],ch[:1],''),('topviews',L['topviews'],ch,''),('videos',L['topvideos'],vi,''),('month',L['activity'],[(name,str(v),'') for (_,name),v in sorted(months.items())],''),('weekday',L['weekday'],favorite,''),('streak',L['streak'],[(L['streakdays'],str(best),'')],''),('unique',L.get('unique_title',L['uniquechannels']+' / '+L['uniquevideos']),[(L['uniquechannels'],str(len(channels)),''),(L['uniquevideos'],str(len(videos)),'')],''),('summary',L['overview'],ch[:1]+vi[:1]+[(t('views'),str(n),''),(L['uniquechannels'],str(len(channels)),''),(L['uniquevideos'],str(len(videos)),''),(L['perday'],f'{n/days:.1f}','')], '')]
def font(size,bold=False):
    candidates=[Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/('segoeuib.ttf' if bold else 'segoeui.ttf'),Path('/usr/share/fonts/truetype/dejavu')/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')]
    for p in candidates:
        if p.exists():return ImageFont.truetype(str(p),size)
    return ImageFont.load_default(size=size)
def render(card,period,theme,L,index=0,thumbs=None,limit=40):
    palettes=[('#25204a','#f7a8ff'),('#173b40','#83e7d6'),('#50243c','#ffb3cb'),('#24365c','#a8caff')]; bg,accent=palettes[index%4] if theme=='colorful' else ('#202124','#ff7777') if theme=='dark' else ('#f4f2ee','#a12642'); fg='#202124' if theme=='light' else '#ffffff'
    im=Image.new('RGB',(1080,640),bg); d=ImageDraw.Draw(im)
    def paste_thumb(image,size,xy):
        from PIL import ImageOps
        mask=Image.new("L",size,0); ImageDraw.Draw(mask).rounded_rectangle((0,0,size[0]-1,size[1]-1),radius=8,fill=255)
        im.paste(ImageOps.fit(image,size),xy,mask)
    def placeholder(x,y,size,video):
        w,h=size; cx=x+w/2; cy=y+h/2
        from PIL import ImageColor
        base=ImageColor.getrgb(bg); ink=ImageColor.getrgb(fg)
        muted=tuple(round(a*.88+b*.12) for a,b in zip(base,ink))
        d.rounded_rectangle((x,y,x+w-1,y+h-1),radius=8,fill=muted)
        if video:
            d.polygon([(cx-8,cy-12),(cx-8,cy+12),(cx+13,cy)],fill=accent)
        else:
            d.ellipse((cx-8,cy-19,cx+8,cy-3),fill=accent)
            d.rounded_rectangle((cx-15,cy+1,cx+15,cy+17),radius=8,fill=accent)
    def txt(x,y,s,size=32,bold=False,color=fg,width=960,maxlines=2):
        f=font(size,bold); lines=[]; line=''
        for word in str(s).split():
            for piece in textwrap.wrap(word,width= max(8,int(width/(size*.65))),break_long_words=True,break_on_hyphens=False) or ['']:
                test=(line+' '+piece).strip()
                if d.textlength(test,font=f)>width and line:lines.append(line);line=piece
                else:line=test
        if line:lines.append(line)
        if len(lines)>maxlines:lines=lines[:maxlines];lines[-1]=lines[-1].rstrip()+'…'
        for line in lines:d.text((x,y),line,font=f,fill=color);y+=size+8
        return y
    key,title,rows,note=card
    txt(56,35,period,26,color=accent); y=txt(56,88,title,46,True,maxlines=2)+24
    if not rows:txt(56,y,L['empty'],38)
    if key=='summary':
        y-=12
        from PIL import ImageOps
        for name,value,id in rows:
            if not id:continue
            is_video=any(id==r[2] for r in rows if r[2]) and len(id)==11 and '/' not in id; size=(124,70) if is_video else (70,70); image=(thumbs or {}).get(id)
            if image:paste_thumb(image,size,(56,int(y)))
            else:placeholder(56,y,size,is_video)
            txt(196,y,shorten(name,limit),30,True,width=824,maxlines=1);txt(196,y+35,value,26,color=accent);y+=82
        for i,(name,value,id) in enumerate(r for r in rows if not r[2]):
            x=56+(i%2)*490; yy=y+(i//2)*92; d.rounded_rectangle((x,yy,x+460,yy+84),radius=15,outline=accent,width=2);txt(x+15,yy+5,name,23,width=430,maxlines=1);txt(x+15,yy+32,value,36,True,accent,width=430,maxlines=1)
    elif key=='month':
        # Fit arbitrary ranges by showing the latest 12 active months.
        rows=rows[-12:]; peak=max([int(v) for _,v,_ in rows] or [1]); step=min(34,400/max(1,len(rows)))
        for name,value,_ in rows:
            txt(56,y,name,22,width=180,maxlines=1); d.rounded_rectangle((245,y+5,245+int(600*int(value)/peak),y+23),radius=6,fill=accent); d.text((1020,y),value,font=font(22),fill=fg,anchor='ra'); y+=step
    else:
        ranked=key in ('topviews','videos')
        peak=max([int(v.replace(',','')) for _,v,_ in rows] or [1]) if ranked else 1
        value_width=max([d.textlength(v,font=font(30,True)) for _,v,_ in rows] or [0])
        bar_end=int(1020-value_width-24)
        if ranked: y=min(y,194)
        for i,(name,value,id) in enumerate(rows):
            if key in ('topviews','videos','favorite','summary'):
                x=120 if key in ('topviews','videos') else 56
                if key in ('topviews','videos'):txt(56,y,str(i+1),32,True,accent,width=55)
                if id and key in ('topviews','videos','favorite'):
                    image=(thumbs or {}).get(id); size=(100,60) if key=='videos' else (60,60)
                    if image:
                        from PIL import ImageOps
                        paste_thumb(image,size,(x,int(y)))
                    else:placeholder(x,y,size,key=='videos')
                    x+=size[0]+16
                if ranked:
                    f=font(28,True); name=shorten(name,limit)
                    while name and d.textlength(name,font=f)>max(1,bar_end-x):
                        name=name[:-2].rstrip('…')+'…' if len(name)>1 else ''
                    d.text((x,y),name,font=f,fill=fg)
                    if bar_end>x:
                        d.rounded_rectangle((x,y+40,bar_end,y+50),radius=5,outline=accent,width=1)
                        length=round((bar_end-x)*int(value.replace(',',''))/max(1,peak))
                        if length>0:d.rounded_rectangle((x,y+40,x+length,y+50),radius=5,fill=accent)
                else:txt(x,y,shorten(name,limit),28,True,width=850-x,maxlines=2)
                d.text((1020,y),value,font=font(30,True),fill=fg,anchor='ra');y+=79
            else:
                y=txt(56,y,name,30,width=960,maxlines=2);y=txt(56,y,value,52,True,accent,maxlines=1)+15
    if note:txt(56,im.height-75,note,18,color=accent,maxlines=2)
    txt(56,im.height-40,L['unofficial'],20,color=fg,maxlines=1)
    mask=Image.new('L',im.size,0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,im.width-1,im.height-1),radius=30,fill=255)
    im.putalpha(mask)
    return im
class Presentation:
    def __init__(self,gui):
        import sys
        recap=sys.modules[gui.__class__.__module__]
        self.gui=gui; a,b=gui.dates(); g,rows=recap.aggregate(gui.rows,a,b); self.L=labels(gui.lang.get()); self.period=f'{a.isoformat()} — {b.isoformat()}'; self.cards=make_cards(g,rows,a,b,gui.t,self.L); self.win=tk.Toplevel(gui.root);self.win.title(self.L['recap']);self.win.configure(bg='#202020');self.win.geometry('600x550');dark_titlebar(self.win);self.win.minsize(480,420);self.theme=tk.StringVar(value='colorful');self.mode='slide';self.index=0;self.hidden=set();self.photos=[];self.full=False;self.thumbs={};self.timer=None;self.playing=False;self.interval=tk.StringVar(value='10')
        self.win.bind('<Escape>',lambda e:self.fullscreen(False));self.win.bind('<Left>',lambda e:self.move(-1));self.win.bind('<Right>',lambda e:self.move(1));bar=tk.Frame(self.win,bg='#202020',borderwidth=0,highlightthickness=0,relief='flat');bar.pack(fill='x',padx=10,pady=(10,0));
        for i,(key,fn) in enumerate([('fullscreen',self.fullscreen),('png',lambda:self.export(False)),('all',lambda:self.export(True)),('hide',self.privacy)]):attach(ttk.Button(bar,text=self.L[key],command=fn),gui.lang.get,key).grid(row=i//4,column=i%4,sticky='ew',padx=(0,6),pady=(0,6));bar.columnconfigure(i%4,weight=1)
        themes=tk.Frame(self.win,bg='#202020',borderwidth=0,highlightthickness=0,relief='flat');themes.pack(fill='x',padx=10,pady=(0,6));ttk.Label(themes,text=self.L['theme']).pack(side='left');
        for k in ('colorful','dark','light'):attach(ttk.Radiobutton(themes,text=self.L[k],variable=self.theme,value=k,command=self.draw),gui.lang.get,'theme').pack(side='left',padx=(0,6))
        attach(ttk.Button(themes,text=self.L['thumbnails'],command=self.download),gui.lang.get,'thumbnails').pack(side='left'); self.controls=(bar,themes);self.canvas=tk.Canvas(self.win,bg='#202020',highlightthickness=0);self.scroll=ttk.Scrollbar(self.win,command=self.canvas.yview);self.canvas.configure(yscrollcommand=self.scroll.set);self.canvas.pack(fill='both',expand=True);self.nav=tk.Frame(self.win,bg='#202020',borderwidth=0,highlightthickness=0,relief='flat');self.nav.pack(side='bottom',fill='x',before=self.canvas,padx=10,pady=(6,10));self.navrow=tk.Frame(self.nav,bg='#202020',borderwidth=0,highlightthickness=0);self.navrow.pack(fill='x',pady=(0,8));self.navrow.columnconfigure(1,weight=1);self.prevbtn=attach(ttk.Button(self.navrow,text=self.L['prev'],command=lambda:self.move(-1)),gui.lang.get,'prev');self.prevbtn.grid(row=0,column=0,padx=(0,6));self.dots=tk.Frame(self.navrow,bg='#202020',borderwidth=0,highlightthickness=0);self.dots.grid(row=0,column=1);self.nextbtn=attach(ttk.Button(self.navrow,text=self.L['next'],command=lambda:self.move(1)),gui.lang.get,'next');self.nextbtn.grid(row=0,column=2,padx=(6,0));self.playbtn=ttk.Button(self.nav,text=extra(gui.lang.get(),'play'),command=self.toggle_play);attach(self.playbtn,gui.lang.get,lambda:'pause' if self.playing else 'play').pack(side='left',padx=(0,10));attach(ttk.Combobox(self.nav,textvariable=self.interval,values=['5','10','15','30'],width=4,state='readonly'),gui.lang.get,'seconds').pack(side='left',padx=(0,6));ttk.Label(self.nav,text=extra(gui.lang.get(),'seconds')).pack(side='left');self.counter=ttk.Label(self.nav);self.counter.pack(side='right',padx=(6,0));self.win.bind('<space>',lambda e:self.move(1));self.canvas.bind('<Button-1>',lambda e:self.move(1 if e.x>self.canvas.winfo_width()/2 else -1) if self.mode=='slide' else None);self.win.protocol('WM_DELETE_WINDOW',self.close);self.win.bind('<Destroy>',self.cleanup,add='+');tips(self.win);self.canvas.bind('<Configure>',lambda e:self.schedule_draw());self.canvas.bind('<MouseWheel>',lambda e:self.canvas.yview_scroll(-int(e.delta/120),'units') if getattr(self,'can_scroll',False) else None);self.draw()
    def cleanup(self,event):
        if event.widget is not self.win:return
        for name in ('timer','draw_job','download_job'):
            job=getattr(self,name,None)
            if job is not None:
                self.win.after_cancel(job);setattr(self,name,None)
    def close(self):
        self.stop()
        self.win.destroy()
    def stop(self):
        self.playing=False
        if self.timer is not None:self.win.after_cancel(self.timer);self.timer=None
        self.playbtn.configure(text=extra(self.gui.lang.get(),'play'))
    def toggle_play(self):
        if self.playing:self.stop();return
        self.mode='slide';self.playing=True;self.playbtn.configure(text=extra(self.gui.lang.get(),'pause'));self.draw();self.arm()
    def arm(self):
        if self.timer is not None:self.win.after_cancel(self.timer)
        self.timer=self.win.after(int(self.interval.get())*1000,self.tick) if self.playing else None
    def tick(self):
        self.timer=None
        if self.index>=len(self.visible())-1:self.stop();return
        self.move(1)
    def jump(self,i):
        self.mode='slide';self.index=i;self.draw();self.arm();self.canvas.focus_set()
    def schedule_draw(self):
        if getattr(self,'draw_job',None):self.win.after_cancel(self.draw_job)
        self.draw_job=self.win.after(80,self.redraw)
    def redraw(self):self.draw_job=None;self.draw()
    def download(self):
        if getattr(self,'downloading',False) or not messagebox.askyesno(self.L['thumbnails'],self.L['consent'],parent=self.win):return
        import threading, queue
        from thumbnails import fetch
        self.downloading=True; q=queue.Queue(); ids=[(c[0],id) for c in self.visible() if c[0] in ('favorite','topviews','videos') for _,_,id in c[2] if id]
        def worker():
            for kind,id in set(ids):
                try:q.put((id,fetch(kind,id)))
                except Exception:pass
            q.put(None)
        def poll():
            self.download_job=None
            while not q.empty():
                item=q.get()
                if item is None:self.downloading=False;self.draw();return
                id,img=item
                if img:self.thumbs[id]=img
            self.download_job=self.win.after(100,poll)
        threading.Thread(target=worker,daemon=True).start();self.download_job=self.win.after(100,poll)
    def visible(self):return [c for c in self.cards if c[0] not in self.hidden]
    def images(self,all_cards=False):
        cards=self.visible(); chosen=cards if all_cards else cards[self.index:self.index+1];return [render((c[0],c[1],[r for r in c[2] if not r[2] or (r[2] not in {x[2] for x in self.cards[1][2]} or not {'favorite','topviews'} & self.hidden) and (r[2] not in {x[2] for x in self.cards[3][2]} or 'videos' not in self.hidden)],c[3]) if c[0]=='summary' else c,self.period,self.theme.get(),self.L,self.cards.index(c),self.thumbs,self.gui.title_limit()) for c in chosen]
    def draw(self):
        for w in self.dots.winfo_children():w.destroy()
        for i,c in enumerate(self.visible()):
            dot=tk.Label(self.dots,text='●' if self.mode=='slide' and i==self.index else '○',fg='#c6a4ff' if self.mode=='slide' and i==self.index else '#aaaaaa',bg='#202020',cursor='hand2',font=('Arial',15));dot.pack(side='left',padx=1);dot.bind('<Button-1>',lambda e,i=i:self.jump(i));Tip(dot,c[1])
        self.prevbtn.state(['!disabled'] if self.index>0 else ['disabled']);self.nextbtn.state(['!disabled'] if self.index<len(self.visible())-1 else ['disabled'])
        self.counter.configure(text=f'{self.index+1}/{len(self.visible())}' if self.mode=='slide' and self.visible() else '')
        self.canvas.delete('all'); self.photos=[]
        width=max(1,self.canvas.winfo_width()); height=max(1,self.canvas.winfo_height()); images=self.images()
        # Ordinary cards fit the viewport; only very small viewports may overflow.
        available=max(1,width-24); min_height=200
        natural=images[0].height*min(available/images[0].width,1) if images else 0
        needed=bool(images) and (height<min_height+24 and natural+24>height)
        if needed:
            if not self.scroll.winfo_manager(): self.scroll.pack(side='right',fill='y',before=self.canvas)
        elif self.scroll.winfo_manager(): self.scroll.pack_forget()
        self.can_scroll=needed
        y=12
        for im in images:
            scale=min(available/im.width,max(min_height,height-24)/im.height,1)
            im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.Resampling.LANCZOS)
            photo=ImageTk.PhotoImage(im); self.photos.append(photo)
            self.canvas.create_image(width/2,y,image=photo,anchor='n'); y+=im.height+12
        self.canvas.configure(scrollregion=(0,0,width,max(height,y) if needed else height)); self.canvas.yview_moveto(0)
        self.win.title(self.L['recap']+(f' — {self.index+1}/{len(self.visible())}' if self.visible() else ''))
    def switch(self,mode):self.stop();self.mode='slide';self.index=0;self.draw();self.canvas.focus_set()
    def move(self,delta):
        if self.visible():self.jump(max(0,min(len(self.visible())-1,self.index+delta)))
    def fullscreen(self,value=None):
        self.full=not self.full if value is None else value;self.win.attributes('-fullscreen',self.full)
        if self.full:
            for w in self.controls:w.pack_forget()
            self.canvas.focus_set()
        else:
            for w in self.controls:w.pack(fill='x',before=self.nav,padx=10,pady=(6,0))
        self.draw()
    def privacy(self):
        w=tk.Toplevel(self.win);w.title(self.L['hide']);dark_titlebar(w);vs=[]
        for c in self.cards:
            v=tk.BooleanVar(value=c[0] in self.hidden);vs.append((c[0],v));ttk.Checkbutton(w,text=c[1],variable=v).pack(anchor='w',padx=12,pady=4)
        def apply():self.stop();self.hidden={k for k,v in vs if v.get()};self.index=0;w.destroy();self.draw()
        ttk.Button(w,text='OK',command=apply).pack(pady=8)
    def export(self,all_cards):
        ims=self.images(all_cards)
        
        if not ims:return
        p=filedialog.asksaveasfilename(parent=self.win,defaultextension='.png',filetypes=[('PNG','*.png')]);
        if p:
            try:
                out=Image.new('RGBA',(1080,sum(i.height for i in ims)));y=0
                for im in ims:out.paste(im,(0,y));y+=im.height
                out.save(p)
            except OSError as e:messagebox.showerror('PNG',str(e),parent=self.win)
