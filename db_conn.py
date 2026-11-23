import sqlite3

class db_conn:
    connection = None

    def __init__(self, dbname='oldsport.db'):
        self.connection = sqlite3.connect(dbname)
        self.createTable()
        pass

    def __del__(self):
        self.connection.close()

    def createTable(self):
        cursor = self.connection.cursor()
        sql = """
            CREATE TABLE IF NOT EXISTS issues(
                id      INTEGER PRIMARY KEY,
                name    TEXT NOT NULL,
                year    TEXT,
                month   TEXT,
                day     TEXT,
                number  TEXT,
                number2 TEXT,
                filename TEXT,
                filepath TEXT,
                ext TEXT,
                filesize INTEGER
            )
        """
        cursor.execute(sql)
        self.connection.commit()
        pass

    def isIssueSaved(self, filepath:str)->bool:
        sql = "SELECT id FROM issues WHERE filepath = ?"
        cursor = self.connection.cursor()
        res = cursor.execute(sql, (filepath,))
        if not res.fetchone():
            return False
        return True 

    def saveIssue(self, issueInfo, autocommit=False)->bool:
        filename = issueInfo['filename']
        filepath = issueInfo['path']
        sql = f"""
            SELECT id FROM issues
            WHERE filename = '{filename}' AND filepath='{filepath}' 
        """
        cursor = self.connection.cursor()
        res = cursor.execute(sql)
        if not res.fetchone():
            name = issueInfo['name']
            year = issueInfo['year']
            month = issueInfo['month']
            day = issueInfo['day']
            number = issueInfo['number']
            number2 = issueInfo['number2']
            filename = issueInfo['filename']
            filepath = issueInfo['path']
            ext = issueInfo['ext']
            filesize = issueInfo.get('filesize', 0)
            ins = f"""
                INSERT INTO issues (name, year, month, day, number, number2, filename, filepath, ext, filesize)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(ins, (name, year, month, day, number, number2, filename, filepath, ext, filesize))
            if autocommit:
                self.connection.commit()
            return True
        pass
        return False

    def updateIssue(self, filepath, column, new_value)->bool:
        flds = {
            "#1" : 'name',
            "#2" : 'year',
            "#3" : 'month',
            "#4" : 'day',
            "#5" : 'number',
            "#6" : 'number2'
        }
        field = flds.get(column)
        if field is None:
            return False
        sql = f"UPDATE issues SET {field}=? WHERE filepath=?"
        cursor = self.connection.cursor()
        cursor.execute(sql, (new_value, filepath,))
        self.commit()
        return cursor.rowcount > 0

    def commit(self):
        self.connection.commit()
        return
    
    def getIssueNames(self):
        sql = "SELECT DISTINCT name FROM issues ORDER BY name"
        cursor = self.connection.cursor()
        names = ['все']
        for row in cursor.execute(sql):
            names.append(row[0])
        return names
    
    def getYears(self, name):
        sql = "SELECT DISTINCT year FROM issues WHERE id > 0"
        if name and (name != 'все'):
            sql = f"{sql} AND name='{name}' "
        sql = f"{sql} ORDER BY year"
        cursor = self.connection.cursor()
        years = ['все']
        for row in cursor.execute(sql):
            years.append(row[0])
        return years
    
    def getMonths(self, name, year):
        sql = "SELECT DISTINCT month FROM issues WHERE id > 0"
        if name and (name != 'все'):
            sql = f"{sql} AND name='{name}' "
        if year and (year != 'все'):
            sql = f"{sql} AND year='{year}' "
        sql = f"{sql} ORDER BY month"
        cursor = self.connection.cursor()
        months = ['все']
        for row in cursor.execute(sql):
            months.append(row[0])
        return months
    
    def getDays(self, name, year, month):
        sql = "SELECT DISTINCT day FROM issues WHERE id > 0"
        if name and (name != 'все'):
            sql = f"{sql} AND name='{name}' "
        if year and (year != 'все'):
            sql = f"{sql} AND year='{year}' "
        if month and (month != 'все'):
            sql = f"{sql} AND month='{month}' "
        sql = f"{sql} ORDER BY day"
        cursor = self.connection.cursor()
        days = ['все']
        for row in cursor.execute(sql):
            days.append(row[0])
        return days

    def loadIssues(self, name=None, year=None, month=None, day=None, limit=1000):
        issues = []
        sql = """ 
            SELECT id, name, year, month, day, number, number2, filename, filepath, ext
            FROM issues
            WHERE id > 0 """
        if name and (name != 'все'):
            sql = f"{sql} AND name='{name}' "
        if year and (year != 'все'):
            sql = f"{sql} AND year='{year}' "
        if month and (month != 'все'):
            sql = f"{sql} AND month='{month}' "
        if day and (day != 'все'):
            sql = f"{sql} AND day='{day}' "
        sql = f"{sql} ORDER BY name, year, month, day, number "
        if limit:
            sql = f"{sql} LIMIT {limit}"
        cursor = self.connection.cursor()
        for row in cursor.execute(sql):
            issues.append({ 
                'name' : row[1],
                'year' : row[2],            
                'month' : row[3],            
                'day' : row[4],            
                'number' : row[5],            
                'number2' : row[6],            
                'filename' : row[7],            
                'path' : row[8],
                'ext' : row[9]            
            })
        pass
        return issues


