import tkinter as tk
from tkinter import ttk

def shorten(s,n):
    return s if not n or len(s)<=n else s[:n-1]+'…'

class Tip:
    def __init__(self,w,text):
        self.w=w; self.text=text; self.job=None; self.popup=None
        for event,fn in [('<Enter>',self.enter),('<Leave>',self.hide),('<ButtonPress>',self.hide),('<Destroy>',self.hide)]: w.bind(event,fn,add='+')
    def enter(self,e=None):
        self.hide(); self.job=self.w.after(600,self.show)
    def show(self):
        self.job=None; text=self.text() if callable(self.text) else self.text
        if not text:return
        self.popup=tk.Toplevel(self.w); self.popup.wm_overrideredirect(True); self.popup.geometry(f'+{self.w.winfo_pointerx()+12}+{self.w.winfo_pointery()+18}'); tk.Label(self.popup,text=text,bg='#353535',fg='white',wraplength=360,padx=8,pady=5).pack()
    def hide(self,e=None):
        if self.job is not None:self.w.after_cancel(self.job);self.job=None
        if self.popup is not None:self.popup.destroy();self.popup=None

IMPORT={'en':'Select your watch-history.json file exported from Google Takeout.','sv':'Välj din visningshistorik i JSON-format från Google Takeout.','de':'Wähle die JSON-Wiedergabeverlaufdatei aus Google Takeout.','nl':'Selecteer je JSON-kijkgeschiedenis uit Google Takeout.','fr':'Sélectionnez le fichier JSON de votre historique Google Takeout.','es':'Selecciona el historial JSON exportado de Google Takeout.'}
EXTRA={'en':'Help|Title limit (0 = unlimited)|Play|Pause|Seconds','sv':'Hjälp|Titelgräns (0 = obegränsat)|Spela|Pausa|Sekunder','de':'Hilfe|Titellimit (0 = unbegrenzt)|Start|Pause|Sekunden','nl':'Help|Titellimiet (0 = onbeperkt)|Afspelen|Pauze|Seconden','fr':'Aide|Limite du titre (0 = illimité)|Lecture|Pause|Secondes','es':'Ayuda|Límite de título (0 = sin límite)|Reproducir|Pausa|Segundos'}
def extra(lang,key):return dict(zip(('help','limit','play','pause','seconds'),EXTRA.get(lang,EXTRA['en']).split('|')))[key]
def tips(w):
    for child in w.winfo_children():
        if isinstance(child,(ttk.Button,ttk.Checkbutton,ttk.Radiobutton)) and not getattr(child,'tip_added',False):Tip(child,lambda c=child:c.cget('text'));child.tip_added=True
        tips(child)

def style_dark(root):
    s=ttk.Style(root); s.theme_use('clam')
    s.configure('.',background='#202020',foreground='#eeeeee',fieldbackground='#303030',bordercolor='#505050',lightcolor='#505050',darkcolor='#505050',troughcolor='#202020',arrowcolor='#aaaaaa',focuscolor='#888888')
    for name in ('TButton','Treeview.Heading','TCombobox','TSpinbox','TEntry','TRadiobutton','TCheckbutton','Vertical.TScrollbar','Horizontal.TScrollbar'):
        s.configure(name,bordercolor='#505050',lightcolor='#505050',darkcolor='#505050',background='#383838' if name in ('TButton','Treeview.Heading','Vertical.TScrollbar','Horizontal.TScrollbar') else '#202020')
        s.map(name,background=[('disabled','#292929'),('pressed','#2b2b2b'),('active','#555555')],foreground=[('disabled','#777777'),('!disabled','#eeeeee')],bordercolor=[('focus','#888888'),('!focus','#505050')],lightcolor=[('active','#555555'),('!active','#505050')],darkcolor=[('active','#555555'),('!active','#505050')])
    from tkinter import font
    bold=font.nametofont('TkDefaultFont').copy(); bold.configure(weight='bold'); root._button_font=bold
    for name in ('TButton','Treeview.Heading'):s.configure(name,font=bold)
    s.configure('TFrame',borderwidth=0,relief='flat'); s.configure('Treeview',background='#252525',fieldbackground='#252525',foreground='#eeeeee',rowheight=27);s.map('Treeview',background=[('selected','#a52b2b')],foreground=[('selected','#ffffff')])
    for name in ('TCombobox','TSpinbox','TEntry'):
        s.configure(name,fieldbackground='#303030',insertcolor='#eeeeee',selectbackground='#505050',selectforeground='#eeeeee')
        s.map(name,fieldbackground=[('disabled','#292929'),('readonly','#303030'),('!disabled','#303030')],selectbackground=[('readonly','#303030')],selectforeground=[('readonly','#eeeeee')])
    # Image-backed ttk borders preserve native widget bindings and keyboard behavior.
    from PIL import Image, ImageDraw, ImageTk
    root._rounded_images=[]
    def rounded(fill, border, radius):
        n=radius*2+5; im=Image.new('RGBA',(n*3,n*3),'#202020'); d=ImageDraw.Draw(im)
        d.rounded_rectangle((1,1,n*3-2,n*3-2),radius=radius*3,fill=fill,outline=border,width=3)
        photo=ImageTk.PhotoImage(im.resize((n,n),Image.Resampling.LANCZOS),master=root)
        root._rounded_images.append(photo); return photo
    for style,old,radius,fill in [('TButton','Button.border',5,'#383838'),('TEntry','Entry.field',6,'#303030'),('TCombobox','Combobox.field',6,'#303030'),('TSpinbox','Spinbox.field',6,'#303030')]:
        element='Rounded.'+old
        normal=rounded(fill,'#505050',radius)
        states=[('disabled',rounded('#292929','#505050',radius)),('focus','pressed',rounded('#2b2b2b','#888888',radius)),('pressed',rounded('#2b2b2b','#505050',radius)),('focus','active',rounded('#555555','#888888',radius)),('focus',rounded(fill,'#888888',radius)),('active',rounded('#555555' if style=='TButton' else fill,'#505050',radius))]
        if element not in s.element_names():s.element_create(element,'image',normal,*states,border=radius+1,padding=2,sticky='nsew')
        def replace(layout):
            return [(element if name==old else name,{**opts,**({'children':replace(opts['children'])} if 'children' in opts else {})}) for name,opts in layout]
        if style == 'TButton':
            # Paint only the custom background; keep the label in a separate
            # foreground layout element, without the native focus/border layer.
            s.layout(style, [(element, {'sticky':'nswe'}),
                             ('Button.padding', {'sticky':'nswe', 'children':[
                                 ('Button.label', {'sticky':'nswe'})]})])
            s.configure(style, padding=(12,6), anchor='center', borderwidth=0, relief='flat')
        else:
            s.layout(style,replace(s.layout(style)))
    # Native clam heading renderer, with flat matching edge colors.
    s.configure('Treeview.Heading', relief='flat', borderwidth=0, background='#383838', bordercolor='#383838', lightcolor='#383838', darkcolor='#383838')
    for option in ('bordercolor','lightcolor','darkcolor'):
        s.map('Treeview.Heading', **{option:[('pressed','#2b2b2b'),('active','#555555'),('!active','#383838')]})
    root.option_add('*TCombobox*Listbox.background','#303030');root.option_add('*TCombobox*Listbox.foreground','#eeeeee');root.option_add('*TCombobox*Listbox.selectBackground','#555555');root.option_add('*TCombobox*Listbox.selectForeground','#eeeeee');root.configure(bg='#202020')

TIP_KEYS='recap export thumbnails slideshow overview prev next fullscreen png all hide theme play pause seconds limit help year start end top kind lang zone ads ambiguous'.split()
TIP_TEXT={
'en':'Create a visual presentation of your viewing statistics.|Save your statistics as a spreadsheet-compatible file.|Retrieve video thumbnails and channel profile pictures from YouTube.|Display one Recap card at a time.|Show all visible Recap cards in a scrollable overview.|Go to the previous card.|Go to the next card.|Display the presentation in fullscreen mode.|Save the current card as a PNG image.|Save all visible cards as one PNG image.|Choose which cards to hide.|Change the visual appearance of your Recap presentation.|Start automatic slideshow playback.|Pause automatic slideshow playback.|Set how long each slideshow card is displayed.|Set the maximum number of characters displayed in titles (0 = unlimited).|Open the application guide and Google Takeout instructions.|Select the year to analyze.|Set the first date (YYYY-MM-DD).|Set the last date (YYYY-MM-DD).|Choose how many results to display.|Choose channels, videos or months.|Choose the interface language.|Set the time zone before importing.|Include advertising records when importing.|Include video records with unconfirmed watch titles.',
'sv':'Skapa en visuell presentation av din visningsstatistik.|Spara statistiken som en kalkylbladskompatibel fil.|Hämta videominiatyrer och kanalbilder från YouTube.|Visa ett kort i taget.|Visa alla synliga kort i en rullningsbar översikt.|Gå till föregående kort.|Gå till nästa kort.|Visa presentationen i helskärm.|Spara aktuellt kort som PNG.|Spara alla synliga kort som en PNG.|Välj vilka kort som ska döljas.|Ändra presentationens utseende.|Starta automatisk uppspelning.|Pausa automatisk uppspelning.|Välj visningstid per kort.|Ange maximal titellängd (0 = obegränsat).|Öppna guiden och instruktionerna för Google Takeout.|Välj år att analysera.|Ange första datum (ÅÅÅÅ-MM-DD).|Ange sista datum (ÅÅÅÅ-MM-DD).|Välj antal resultat.|Välj kanaler, videor eller månader.|Välj gränssnittsspråk.|Ange tidszon före import.|Inkludera annonser vid import.|Inkludera obekräftade videoposter.',
'de':'Erstelle eine visuelle Präsentation deiner Wiedergabestatistik.|Speichere die Statistik als tabellenkompatible Datei.|Lade Videovorschaubilder und Kanalbilder von YouTube.|Zeige jeweils eine Karte.|Zeige alle sichtbaren Karten in einer scrollbaren Übersicht.|Zur vorherigen Karte.|Zur nächsten Karte.|Zeige die Präsentation im Vollbild.|Speichere die aktuelle Karte als PNG.|Speichere alle sichtbaren Karten als PNG.|Wähle auszublendende Karten.|Ändere das Aussehen der Präsentation.|Starte die automatische Wiedergabe.|Pausiere die automatische Wiedergabe.|Lege die Anzeigedauer pro Karte fest.|Lege die maximale Titellänge fest (0 = unbegrenzt).|Öffne die Anleitung für die App und Google Takeout.|Wähle das Analysejahr.|Lege das Startdatum fest (JJJJ-MM-TT).|Lege das Enddatum fest (JJJJ-MM-TT).|Wähle die Anzahl der Ergebnisse.|Wähle Kanäle, Videos oder Monate.|Wähle die Sprache.|Lege die Zeitzone vor dem Import fest.|Importiere auch Werbung.|Importiere auch unbestätigte Videoeinträge.',
'nl':'Maak een visuele presentatie van je kijkstatistieken.|Sla statistieken op als spreadsheetbestand.|Haal videominiaturen en kanaalafbeeldingen op bij YouTube.|Toon één kaart tegelijk.|Toon alle zichtbare kaarten in een scrollbaar overzicht.|Ga naar de vorige kaart.|Ga naar de volgende kaart.|Toon de presentatie op volledig scherm.|Sla de huidige kaart op als PNG.|Sla alle zichtbare kaarten op als PNG.|Kies welke kaarten verborgen worden.|Wijzig het uiterlijk van de presentatie.|Start automatisch afspelen.|Pauzeer automatisch afspelen.|Stel de weergavetijd per kaart in.|Stel de maximale titellengte in (0 = onbeperkt).|Open de handleiding en Google Takeout-instructies.|Kies het analysejaar.|Stel de begindatum in (JJJJ-MM-DD).|Stel de einddatum in (JJJJ-MM-DD).|Kies het aantal resultaten.|Kies kanalen, video’s of maanden.|Kies de interfacetaal.|Stel de tijdzone in vóór import.|Neem advertenties mee bij import.|Neem onbevestigde videoregels mee.',
'fr':'Créez une présentation visuelle de vos statistiques de visionnage.|Enregistrez les statistiques dans un fichier compatible avec un tableur.|Récupérez les miniatures et images de chaînes sur YouTube.|Affichez une carte à la fois.|Affichez toutes les cartes visibles dans un aperçu défilant.|Passez à la carte précédente.|Passez à la carte suivante.|Affichez la présentation en plein écran.|Enregistrez la carte actuelle en PNG.|Enregistrez toutes les cartes visibles en PNG.|Choisissez les cartes à masquer.|Modifiez l’apparence de la présentation.|Lancez la lecture automatique.|Mettez la lecture automatique en pause.|Réglez la durée d’affichage de chaque carte.|Réglez la longueur maximale des titres (0 = illimité).|Ouvrez le guide et les instructions Google Takeout.|Choisissez l’année à analyser.|Définissez la date de début (AAAA-MM-JJ).|Définissez la date de fin (AAAA-MM-JJ).|Choisissez le nombre de résultats.|Choisissez chaînes, vidéos ou mois.|Choisissez la langue de l’interface.|Définissez le fuseau horaire avant l’importation.|Incluez les publicités à l’importation.|Incluez les entrées vidéo non confirmées.',
'es':'Crea una presentación visual de tus estadísticas de visualización.|Guarda las estadísticas en un archivo compatible con hojas de cálculo.|Obtén miniaturas y fotos de canales de YouTube.|Muestra una tarjeta a la vez.|Muestra todas las tarjetas visibles en una vista desplazable.|Ve a la tarjeta anterior.|Ve a la tarjeta siguiente.|Muestra la presentación a pantalla completa.|Guarda la tarjeta actual como PNG.|Guarda todas las tarjetas visibles como PNG.|Elige qué tarjetas ocultar.|Cambia el aspecto de la presentación.|Inicia la reproducción automática.|Pausa la reproducción automática.|Define el tiempo de visualización de cada tarjeta.|Define la longitud máxima de los títulos (0 = sin límite).|Abre la guía y las instrucciones de Google Takeout.|Elige el año que deseas analizar.|Define la fecha inicial (AAAA-MM-DD).|Define la fecha final (AAAA-MM-DD).|Elige cuántos resultados mostrar.|Elige canales, vídeos o meses.|Elige el idioma de la interfaz.|Define la zona horaria antes de importar.|Incluye anuncios al importar.|Incluye registros de vídeo no confirmados.'}
def describe(lang,key):
    if key=='open':return IMPORT.get(lang,IMPORT['en'])
    return dict(zip(TIP_KEYS,TIP_TEXT.get(lang,TIP_TEXT['en']).split('|'))).get(key,'')
def attach(w,lang,key):
    Tip(w,lambda:describe(lang(),key() if callable(key) else key));w.tip_added=True;return w

def set_app_icon(window):
    """Use the bundled executable artwork for Tk window icons as well."""
    import sys
    from pathlib import Path
    from PIL import Image, ImageTk
    path=Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))/'app.ico'
    try:
        if sys.platform == 'win32':
            window.iconbitmap(default=str(path))
        else:
            with Image.open(path) as im:
                window._app_icon=ImageTk.PhotoImage(im.convert('RGBA'), master=window)
            window.iconphoto(True, window._app_icon)
    except (OSError, tk.TclError):
        # A missing or unsupported icon must not prevent startup.
        pass

def dark_titlebar(window):
    """Apply native caption styling after Tk creates/maps its outer HWND."""
    import sys
    if sys.platform != 'win32': return
    def apply():
        try:
            import ctypes as c
            from ctypes import wintypes as w
            user=c.windll.user32
            ancestor=user.GetAncestor
            ancestor.argtypes=[w.HWND,w.UINT]; ancestor.restype=w.HWND
            inner=window.winfo_id()
            wrapper=int(str(window.tk.call('wm','frame',window._w)),0)
            handle=ancestor(wrapper or inner,2) or wrapper or inner
            setter=c.windll.dwmapi.DwmSetWindowAttribute
            setter.argtypes=[w.HWND,w.DWORD,c.c_void_p,w.DWORD]; setter.restype=c.c_long
            def set_attr(attr,value):
                v=c.c_uint32(value); return setter(handle,attr,c.byref(v),c.sizeof(v))
            if set_attr(20,1): set_attr(19,1)
            set_attr(35,0x303030); set_attr(36,0xeeeeee)
            set_attr(34,0x00505050)
            refresh=user.SetWindowPos
            refresh.argtypes=[w.HWND,w.HWND,c.c_int,c.c_int,c.c_int,c.c_int,w.UINT]; refresh.restype=w.BOOL
            refresh(handle,None,0,0,0,0,0x0037)
        except (OSError,AttributeError,tk.TclError,ValueError): pass
    def mapped(event):
        if event.widget is window:
            apply()
    window.bind('<Map>',mapped,add='+')
    jobs=[window.after_idle(apply),window.after(150,apply),window.after(500,apply)]
    def cleanup(event):
        if event.widget is window:
            for job in jobs: window.after_cancel(job)
    window.bind('<Destroy>',cleanup,add='+')

def auto_scrollbar(widget, scrollbar):
    def update(first,last):
        scrollbar.set(first,last)
        if float(first)<=0 and float(last)>=1:
            if scrollbar.winfo_manager(): scrollbar.pack_forget()
        elif not scrollbar.winfo_manager():
            scrollbar.pack(side='right',fill='y',before=widget)
    widget.configure(yscrollcommand=update)
