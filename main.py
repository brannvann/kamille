import tkinter as tk
import tkinter.filedialog as fd
import tkinter.messagebox as mb
import os
import json
import subprocess
import tkinter.ttk as ttk

from issue_info import getIssueInfo

class NewsBrowser(tk.Tk):
    settings = {
        'workdir' : '/home',
        'wnd_width' : '1280',
        'wnd_height' : '800',
        'column_width' : []
    }
    settings_fname = 'settings.json'
    def __init__(self, screenName = None, baseName = None, className = "Tk", useTk = True, sync = False, use = None):
        super().__init__(screenName, baseName, className, useTk, sync, use)
        self.title('Старости спорта')
        self.LoadSettings()
        self.BuildUI()
        if 'workdir' in self.settings.keys() :
            self.ProcessFolder(self.settings['workdir'])            
        pass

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

    def onListBoxClick(self, event):
        cs = self.papers.curselection()
        fpath = self.papers.get(cs)
        #mb.showinfo("путь к файлу", fpath)
        subprocess.call(('xdg-open', fpath))
        pass

    def onTableClick(self, event):
        curitem = self.treew.focus()
        fpath = self.treew.item(curitem)['values'][-1]
        #fpath = self.papers.get(cs)
        mb.showinfo("путь к файлу", fpath)
        subprocess.call(('xdg-open', fpath))
        pass

    def onTableBtnRelease(self, event):
        cols = []
        for indx in range(1,9):
            cols.append(self.treew.column(f'#{indx}','width'))
        pass
        self.settings['column_width'] = cols
        self.SaveSetting()

    def BuildUI(self):
        self.geometry("1280x800+10+10")
        self.rowconfigure(0,weight=0)
        self.rowconfigure(1,weight=1)
       # self.rowconfigure(2,weight=1)
        self.columnconfigure(0,weight=0)
        self.columnconfigure(1,weight=1)
        self.browse = tk.Button(self, text='задать каталог', command=self.BrowseFolder)
        self.folder = tk.Entry(self)
        self.papers = tk.Listbox(self)
        self.browse.grid(row=0, column=0, sticky=tk.W)
        self.folder.grid(row=0, column=1, sticky=tk.W+tk.E)
        #self.papers.grid(row=1, column=0, columnspan=2, sticky='nswe')
        self.papers.bind('<Double-1>', self.onListBoxClick)
        columns = ("#1", "#2", "#3", "#4", "#5", "#6","#7", "#8", "#9")
        self.treew = ttk.Treeview(self, show='headings', columns=columns)
        self.treew.heading("#1", text = 'Название')
        self.treew.heading("#2", text = 'год')
        self.treew.heading("#3", text = 'месяц')
        self.treew.heading("#4", text = 'день')
        self.treew.heading("#5", text = 'номер')
        self.treew.heading("#6", text = 'номер общ')
        self.treew.heading("#7", text = 'тип')
        self.treew.heading("#8", text = 'путь к файлу')
        self.treew.grid(row=1, column=0, columnspan=2, sticky='nswe')
        self.treew.bind('<ButtonRelease-1>', self.onTableBtnRelease)
        self.treew.bind('<Double-1>', self.onTableClick)
        if 'column_width' in self.settings.keys():
            cols = self.settings['column_width']
            for col_indx, col_width in enumerate(cols):
                self.treew.column(f'#{col_indx+1}', width=col_width, stretch=False)
            pass
        pass

    def BrowseFolder(self):
        if dirpath := fd.askdirectory(title='каталог с pdf', initialdir=(self.settings['workdir'])):
            self.ProcessFolder(dirpath=dirpath)
            self.SaveSetting()
        return
    
    def ProcessFolder(self, dirpath):
        self.folder.delete(0,tk.END)
        self.folder.insert(0,dirpath)
        self.settings['workdir'] = dirpath
        self.treew.delete(*self.treew.get_children())
        for root, dirs, files in os.walk(dirpath):
            for fname in files:
                fpath = os.path.join(root, fname)
                self.papers.insert(tk.END, fpath)
                issue = getIssueInfo(fname)
                self.treew.insert("", tk.END, values=(issue['name'], issue['year'], issue['month'], issue['day'], 
                    issue['number'], issue['number2'], issue['ext'], fpath))
            pass
        pass
        return



if __name__ == '__main__':
    app = NewsBrowser()
    app.mainloop()