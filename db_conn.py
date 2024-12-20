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
                filepath TEXT
            )
        """
        cursor.execute(sql)
        self.connection.commit()
        pass

    def saveIssue(self, issueInfo, filename, filepath, autocommit=False)->bool:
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
            ins = f"""
                INSERT INTO issues (name, year, month, day, number, number2, filename, filepath)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(ins, (name, year, month, day, number, number2, filename, filepath))
            if autocommit:
                self.connection.commit()
            return True
        pass
        return False

    def commit(self):
        self.connection.commit()
        return



