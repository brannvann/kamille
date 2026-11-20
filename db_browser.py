import tkinter as tk
import json
import subprocess
import tkinter.ttk as ttk
from db_conn import db_conn
from table_view import createIssueTable, addIssueToTable
import tkinter.filedialog as fd

from db_update import DbUpdater

class DbSqlite3Browser(ttk.Frame):
    settings = {
        'workdir' : '/home',
        'column_width' : [],
        'limit' : 20,
        'db_files' : []
    }
    settings_fname = 'settings_db_browser.json'
    conn = None

    def __init__(self, master = None, conn:db_conn = None, *, border = "", borderwidth = "", class_ = "", cursor = "", height = 0, 
                 name = "", padding = "", relief = "", style = "", takefocus = "", width = 0):
        super().__init__(master, border=border, borderwidth=borderwidth, class_=class_, cursor=cursor, height=height, 
                         name=name, padding=padding, relief=relief, style=style, takefocus=takefocus, width=width)
        self.conn = conn
        self.LoadSettings()
        self.BuildGUI()
        self.updateData()
        pass

    def SaveSetting(self):
        with open(self.settings_fname, 'w') as ofs:
            json.dump(self.settings, ofs)
        pass

    def LoadSettings(self)->bool:
        try:
            with open(self.settings_fname, "r") as ifs:
                self.settings = json.load(ifs)
            if ('db_files' not in self.settings.keys()):
                self.settings['db_files'] = []
        except:
            print(f"cannot read settings")
            return False
        return True

    def BuildGUI(self):
        self.rowconfigure(0,weight=0)
        self.rowconfigure(1,weight=1)
        for col_indx in range(12):
            self.columnconfigure(col_indx, weight=0)    
        self.columnconfigure(12,weight=1)

        self.labelb = ttk.Label(self, text='База ')
        self.labelb.grid(row=0, column=0, sticky=tk.E)
        self.db_names = ttk.Combobox(self)
        self.db_names.grid(row=0, column=1, sticky=tk.E)
        self.db_names.bind('<<ComboboxSelected>>', lambda event: self.updateDB())

        self.label1 = ttk.Label(self, text='Издание ')
        self.label1.grid(row=0, column=2, sticky=tk.E)
        self.names = ttk.Combobox(self)
        self.names.grid(row=0, column=3, sticky=tk.E)
        self.names.bind('<<ComboboxSelected>>', lambda event: self.updateData())
        self.label2 = ttk.Label(self, text='год ')
        self.label2.grid(row=0, column=4, sticky=tk.E)
        self.year = ttk.Combobox(self)
        self.year.grid(row=0, column=5, sticky=tk.E)
        self.year.bind('<<ComboboxSelected>>', lambda event: self.updateData())
        self.label3 = ttk.Label(self, text='месяц ')
        self.label3.grid(row=0, column=6, sticky=tk.E)
        self.month = ttk.Combobox(self)
        self.month.grid(row=0, column=7, sticky=tk.E)
        self.month.bind('<<ComboboxSelected>>', lambda event: self.updateData())
        self.label4 = ttk.Label(self, text='день ')
        self.label4.grid(row=0, column=8, sticky=tk.E)
        self.day = ttk.Combobox(self)
        self.day.grid(row=0, column=9, sticky=tk.E)
        self.day.bind('<<ComboboxSelected>>', lambda event: self.updateData())
        self.label5 = ttk.Label(self, text='лимит ')
        self.label5.grid(row=0, column=10, sticky=tk.E)
        self.limit = tk.Entry(self, text='лимит')
        self.limit.grid(row=0, column=11, sticky=tk.E)
        self.updateBtn = tk.Button(self, text='Добавить файлы', command=self.addFilesToDB)
        self.updateBtn.grid(row=0, column=12, sticky=tk.E)
        self.treew = createIssueTable(self, self.settings)
        self.treew.grid(row=1, column=0, columnspan=13, sticky='nswe')

    def onTableClick(self, event):
        curitem = self.treew.focus()
        fpath = self.treew.item(curitem)['values'][-1]
        subprocess.call(('xdg-open', fpath))
        pass

    def onTableBtnRelease(self, event):
        cols = [self.treew.column(f'#{indx}','width') for indx in range(1,9)]
        self.settings['column_width'] = cols
        self.SaveSetting()


    def updateDbNames(self):
        curdbname = self.db_names.get()
        names = self.settings['db_files']
        names.append('добавить')
        self.db_names.configure(values = names)
        if curdbname and (curdbname in names):
            self.db_names.set(curdbname)
        else:
            pass
        pass

    def updateDB(self):
        curdbname = self.db_names.get()
        if curdbname == 'добавить':
            pass
        pass
        self.db_names.set(curdbname)

    def updateNames(self):
        curname = self.names.get()
        names = self.conn.getIssueNames()
        self.names.configure(values = names)
        if curname and (curname in names):
            self.names.set(curname)
        else:
            self.names.set('все')
        pass

    def updateYears(self):
        curyear = self.year.get()
        years = self.conn.getYears(name=self.names.get())
        self.year.configure(values = years)
        if curyear and (curyear in years):
            self.year.set(curyear)
        else:
            self.year.set('все')
        pass

    def updateMonths(self):
        curmonth = self.month.get()
        values = self.conn.getMonths(name=self.names.get(), year=self.year.get())
        self.month.configure(values = values)
        if curmonth and (curmonth in values):
            self.month.set(curmonth)
        else:
            self.month.set('все')
        pass

    def updateDays(self):
        curday = self.day.get()
        values = self.conn.getDays(name=self.names.get(), year=self.year.get(), month=self.month.get())
        self.day.configure(values = values)
        if curday and (curday in values):
            self.day.set(curday)
        else:
            self.day.set('все')
        pass

    def updateData(self):
        #self.updateDbNames()
        self.updateNames()
        self.updateYears()
        self.updateMonths()
        self.updateDays()
        self.treew.delete(*self.treew.get_children())
        issues = self.conn.loadIssues(
            name=self.names.get(), year=self.year.get(), month=self.month.get(), day=self.day.get(), limit = self.limit.get())
        for issue in issues:
            addIssueToTable(self.treew, issue)    
        pass

    def addFilesToDB(self):
        if dirpath := fd.askdirectory(title='каталог с pdf', initialdir=(self.settings['workdir'])):
            self.settings['workdir'] = dirpath
            dlg = DbUpdater(self, dirpath=dirpath)
        return
    