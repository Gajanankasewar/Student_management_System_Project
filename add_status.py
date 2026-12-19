# import sqlite3 as sq
# con=sq.connect("our_student.db")
# cur=con.cursor()
# # cur.execute("ALTER TABLE student ADD COLUMN status TEXT DEFAULT 'Active' ")
# cur.execute("SELECT name,status FROM student")
# data=cur.fetchall()
# print(data)
# con.commit()
# con.close()

# # print("Status Column added Successfully")
# print("Student status verification completed")


import sqlite3 as sq

con=sq.connect("our_student.db")
cur=con.cursor()
cur.execute("PRAGMA table_info(student)")
print(cur.fetchall())

# cur.execute("ALTER TABLE student DROP COLUMN COLOUMN")

con.commit()
con.close()

print("Extra Column Deleted Successfully")