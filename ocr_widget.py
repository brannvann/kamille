import tkinter as tk
import tkinter.ttk as ttk
import tkinter.filedialog as fd
from pdf2image import convert_from_path
import os
from PIL import Image, ImageTk
import json


class OcrWidget(ttk.Frame):
    page_list = None
    page_view = None
    pages = []
    pages_path = []
    settings = {
        'filepath' : '',
        'pages' : []
    }
    settings_fname = 'settings_ocr_widget.json'
    canvas_image = None

    def __init__(self, master = None, filepath = None, *, border = "", borderwidth = "", class_ = "", cursor = "", height = 0, 
                 name = "", padding = "", relief = "", style = "", takefocus = "", width = 0):
        super().__init__(master, border=border, borderwidth=borderwidth, class_=class_, cursor=cursor, height=height, 
                name=name, padding=padding, relief=relief, style=style, takefocus=takefocus, width=width)
        self.LoadSettings()
        self.BuildGUI()

    def SaveSetting(self):
        with open(self.settings_fname, 'w') as ofs:
            json.dump(self.settings, ofs)
        pass

    def LoadSettings(self)->bool:
        try:
            with open(self.settings_fname, "r") as ifs:
                self.settings = json.load(ifs)
        except:
            print(f"cannot read settings")
            return False
        return True
    
    def LoadPagesFromSettings(self)->bool:
        self.filename.delete(0, tk.END)
        self.filename.insert(0, self.settings['filepath'])
        self.pages_path = self.settings['pages']
        for imgpath in self.pages_path:
            self.page_list.insert(tk.END, imgpath)
            im = Image.open(imgpath)
            self.pages.append(im)
        pass 
        if self.pages:
            tkimage = ImageTk.PhotoImage(image=self.pages[0])
            self.canvas_image = self.page_view.create_image(0, 0, image=tkimage, anchor='nw')
        pass    
        return True

    def BuildGUI(self):
        f1 = tk.Frame(self)
        self.openbtn = tk.Button(f1, text='открыть файл', command=self.BrowseFile)
        self.filename = tk.Entry(f1)
        self.openbtn.pack( side=tk.LEFT, anchor=tk.N, fill=tk.X )
        self.filename.pack( side=tk.LEFT, anchor=tk.N, fill=tk.X, expand=True )
        f1.pack(side=tk.TOP, fill=tk.X)
        
        f2 = tk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.page_list = tk.Listbox(f2)
        #self.page_view = tk.Label(f2, bg="blue")
        self.page_view = tk.Canvas(f2, width=800, height=800)
        f2.add(self.page_list)
        f2.add(self.page_view)
        f2.pack(side=tk.TOP, anchor=tk.S, fill=tk.BOTH, expand=True)
        self.page_list.bind('<<ListboxSelect>>', self.onPageSelect)

        self.LoadPagesFromSettings()
        pass

    def BrowseFile(self):
        filetypes = ( ('PDF files', '*.pdf' ), ('Images', '*.jpg') )
        if filepath:=fd.askopenfilename(title='Газета или журнал', filetypes=filetypes):
            self.OpenFile(filepath=filepath)
        pass

    def OpenFile(self, filepath):
        self.filename.delete(0, tk.END)
        self.filename.insert(0, filepath)
        self.pages_path = []
        self.pages = []
        if filepath.split('.')[-1] == 'pdf':
            self.pages = convert_from_path(filepath)
        else:
            pass
        curdir = os.path.dirname(os.path.realpath(__file__))
        if self.pages:
            for indx, img in enumerate(self.pages):
                imgpath = f"{curdir}/temp/page{indx}.jpg" 
                img.save(imgpath)
                self.pages_path.append(imgpath)
                self.page_list.insert(tk.END, imgpath)
            pass
        pass
        self.settings['filepath'] = filepath
        self.settings['pages'] = self.pages_path
        self.SaveSetting()
        return
    
    def onPageSelect(self, evt):
        index = int(self.page_list.curselection()[0])
        #self.page_view.config(text=str(index))
        #self.page_view.config(image=self.pages[index])
        image=self.pages[index]
        #image = image.resize((500, 500), Image.Resampling.LANCZOS)
        tkimage = ImageTk.PhotoImage(image=image)
        #self.page_view.config(image=tkimage)
        #self.page_view.create_image(0, 0, image=tkimage)
        self.page_view.itemconfig(self.canvas_image, image=tkimage)
        return