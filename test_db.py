import sqlite3

def check():
    conn = sqlite3.connect('instance/rbgestao.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, type, amount, project_id, description FROM transactions ORDER BY id DESC LIMIT 10')
    rows = cursor.fetchall()
    
    with open('db_output.txt', 'w') as f:
        f.write(str(rows))

if __name__ == '__main__':
    check()
