import sqlite3 as sq
from flask import *
app=Flask(__name__)
app.secret_key="student_management"

from reportlab.pdfgen import canvas
from io import BytesIO

from werkzeug.utils import secure_filename
import os

from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash


@app.route("/",methods=["GET","POST"])
def login():
    if "admin" in session:
        return redirect("/home")
    
    if request.method=="POST":
        username=request.form["username"]
        password=request.form["password"]
        if username=="admin" and password=="admin":
            session["admin"]=username

            return redirect(url_for("home"))
        else:
            return "Login Failed"

    return render_template("login.html")

@app.route("/home")
def home():
    if "admin" in session:
        con=sq.connect("our_student.db")
        cur=con.cursor()

        cur.execute("select course,COUNT(*) FROM student GROUP BY course")
        data=cur.fetchall()
        con.commit()
        course_count=dict(data)

        cur.execute("select course, count(*) from student WHERE status='Active' GROUP BY course")
        active_data=cur.fetchall()
        active_count=dict(active_data)
        con.close()

        return render_template("home.html",course_count=course_count,active_count=active_count)
    else:
        return redirect("/")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/add")
def add():
    if "admin" in session:
        return render_template("add.html")
    else:
        return redirect("/")

@app.route("/view")
def view():
    if "admin" in session:

        con=sq.connect("our_student.db")
        cur=con.cursor()
        name = request.args.get("name")
        course = request.args.get("course")
        query = "SELECT * FROM student WHERE 1=1"
        values = []

    ##addd name condition
        if name:
            query += " AND name LIKE ?"
            values.append("%" + name + "%")

    ##add course condition 
        if course:
            query += " AND course = ?"
            values.append(course)

        cur.execute(query, values)
        data = cur.fetchall()
        con.commit()
        con.close()
        return render_template("view.html",data=data)
    else:
        return redirect("/")

@app.route("/formsave",methods=["GET","POST"])
def formsave():
    if request.method=="POST":
        nm=request.form["name"]
        em=request.form["email"]
        cn=request.form["contact"]
        dob=request.form["dob"]
        gn=request.form["gender"]
        cr=request.form["course"]
        ad=request.form["address"]
        photo = request.files["photo"]
        filename = secure_filename(photo.filename)

        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("create table if not exists student(id INTEGER PRIMARY KEY AUTOINCREMENT,name varchar(30),email varchar(30),contact varchar(10),dob date,gender varchar(10),course varchar(30),address varchar(30),photo varchar(100))")
        cur.execute("insert into student(name,email,contact,dob,gender,course,address) values(?,?,?,?,?,?,?)",[nm,em,cn,dob,gn,cr,ad])

        student_id = cur.lastrowid
        extension = os.path.splitext(filename)[1] 
        filename = "student_" + str(student_id) + extension 
        photo.save("static/images/" + filename)
        cur.execute("UPDATE student SET photo=? WHERE id=?", [filename, student_id])
        con.commit()
        con.close()
    
        return redirect(url_for("view"))
    else:
        return "Something Went Wrong"

@app.route("/delete/<int:id>")
def delete(id):
    if "admin" in session:
        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("delete from student where id=?",[id])
        con.commit()
        return redirect(url_for("view"))
    else:
        return redirect("/")

@app.route("/update/<int:id>")
def update(id):
    if "admin" in session:
        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("select * from student where id=?",[id])
        data=cur.fetchone()
        con.commit()
        return render_template("update.html",data=data)
    else:
        return redirect("/")


@app.route("/profilesave", methods=["POST","GET"])
def profilesave():
    if "admin" in session:
        if request.method=="POST":
            id=request.form["id"]
            nm=request.form["name"]
            em=request.form["email"]
            cn=request.form["contact"]
            dob=request.form["dob"]
            gn=request.form["gender"]
            cr=request.form["course"]
            ad=request.form["address"]

            photo = request.files["photo"]

            con=sq.connect("our_student.db")
            cur=con.cursor()

            if photo.filename != "":
                filename = secure_filename(photo.filename)
                extension = os.path.splitext(filename)[1]
                filename = "student_" + str(id) + extension

                photo.save("static/images/" + filename)

                cur.execute("update student set name=?,email=?,contact=?,dob=?,gender=?,course=?,address=?,photo=? where id=?",
                [nm,em,cn,dob,gn,cr,ad,filename,id])

            else:
                cur.execute("update student set name=?,email=?,contact=?,dob=?,gender=?,course=?,address=? where id=?",
                [nm,em,cn,dob,gn,cr,ad,id])

            con.commit()
            con.close()

            return redirect(url_for("view"))
        else:
            return "something Went Wrong"
    else:
        return redirect("/")
 


@app.route("/view/<course>")
def course(course):
    if "admin" in session:
        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("select * from student where course=?",[course])
        data=cur.fetchall()
        

        con.commit()
        con.close()
        return render_template("view.html",data=data)
    else:
        return redirect("/")
    
@app.route("/status/<int:id>",methods=["POST","GET"])
def status(id):
    if "admin" in session:
        status=request.form["status"]
        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("UPDATE student SET status=? WHERE id=?",[status,id])
        con.commit()
        con.close()
        return redirect(url_for("view"))
    else:
        return redirect("/")
    
@app.route("/idcard/<int:id>")
def idcard(id):
        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("select * from student where id=?",[id])
        data=cur.fetchone()
        con.commit()
        con.close()
        return render_template("idcard.html",data=data)

@app.route("/student-id-list")
def student_id_list():
    if "admin" in session:
        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("select * from student")
        data=cur.fetchall()
        con.close()
        return render_template("idcard_list.html",data=data)
    else:
        return redirect("/")

@app.route("/student_profile_list")
def student_profile_list():
    if "admin" in session:
        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("select * from student")
        data=cur.fetchall()
        con.close()
        return render_template("student_profile_list.html",data=data)
    else:
        return redirect("/")


@app.route("/student_profile/<int:id>")
def view_profile(id):
    if "admin" in session:
        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("select * from student where id=?",[id])
        data=cur.fetchone()
        con.close()
        return render_template("student_profile.html",data=data)
    else:
        return redirect("/")


@app.route("/export_records")
def export_records():
    if "admin" in session:
        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("select id,name from student")
        data=cur.fetchall()
        return render_template("export_records.html",data=data)



# @app.route("/generate_student_pdf", methods=["POST","GET"])
# def generate_student_pdf():
#     if "admin" in session:
#         student_id=request.form.get("student_id")
#         con=sq.connect("our_student.db")
#         cur=con.cursor()
#         cur.execute("select * from student where id=?",(student_id,))
#         data=cur.fetchone()
#         con.close()

#         pdf_file = BytesIO()
#         pdf = canvas.Canvas(pdf_file)

#         pdf.setTitle("Student Profile Report")
#         pdf.setFont("Helvetica-Bold", 20)
#         pdf.drawString(180, 800, "Student Profile Report")

#         pdf.drawString(100, 740, "Personal Details")

#         pdf.setFont("Helvetica", 11)
#         pdf.drawString(100, 710, f"Student ID: {data[0]}")
#         pdf.drawString(100, 685, f"Name: {data[1]}")
#         pdf.drawString(100, 660, f"Email: {data[2]}")
#         pdf.drawString(100, 635, f"Contact: {data[3]}")
#         pdf.drawString(100, 610, f"Date of Birth: {data[4]}")
#         pdf.drawString(100, 585, f"Gender: {data[5]}")

#         pdf.setFont("Helvetica-Bold", 14)
#         pdf.drawString(100, 540, "Academic Details")

#         pdf.setFont("Helvetica", 11)
#         pdf.drawString(100, 510, f"Course: {data[6]}")
#         pdf.drawString(100, 485, f"Address: {data[7]}")
#         pdf.drawString(100, 460, f"Status: {data[8]}")

#         pdf.save()
#         pdf_file.seek(0)

#         return send_file(pdf_file, as_attachment=True,
#                  download_name=f"Student_{data[0]}_Profile.pdf",
#                  mimetype="application/pdf")
    
#     return redirect("/")







from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from reportlab.lib.utils import ImageReader

@app.route("/generate_student_pdf", methods=["POST", "GET"])
def generate_student_pdf():

    if "admin" in session:

        student_id = request.form.get("student_id")

        con = sq.connect("our_student.db")
        cur = con.cursor()
        cur.execute("select * from student where id=?", (student_id,))
        data = cur.fetchone()
        con.close()

        pdf_file = BytesIO()
        pdf = canvas.Canvas(pdf_file, pagesize=A4)

        pdf.setTitle("Student Profile Report")

        # Header
        pdf.setFillColor(HexColor("#263D35"))
        pdf.rect(0, 740, 595, 102, fill=1, stroke=0)

        pdf.setFillColor(white)
        pdf.setFont("Helvetica-Bold", 21)
        pdf.drawString(50, 795, "STUDENT PROFILE")

        pdf.setFont("Helvetica", 10)
        pdf.drawString(50, 775, "STUDENT MANAGEMENT SYSTEM")

        pdf.setFillColor(HexColor("#B6C9BE"))
        pdf.drawRightString(545, 775, "STUDENT REPORT")

        # Personal Details Heading
        pdf.setFillColor(HexColor("#263D35"))
        pdf.setFont("Helvetica-Bold", 15)
        pdf.drawString(50, 700, "Personal Information")

        pdf.setStrokeColor(HexColor("#B6C9BE"))
        pdf.line(50, 685, 545, 685)


    # Student Photo

    if data[9]:
        photo_path = os.path.join(app.root_path, "static", "images", data[9])

    if os.path.exists(photo_path):
        pdf.drawImage(
            photo_path,
            430, 550,
            width=90,
            height=110,
            preserveAspectRatio=True,
            mask='auto'
        )


        # Personal Details
        details = [
            ("Student ID", data[0]),
            ("Full Name", data[1]),
            ("Email Address", data[2]),
            ("Contact Number", data[3]),
            ("Date of Birth", data[4]),
            ("Gender", data[5])
        ]

        y = 655

        for label, value in details:

            pdf.setFillColor(HexColor("#777777"))
            pdf.setFont("Helvetica", 10)
            pdf.drawString(60, y, label)

            pdf.setFillColor(HexColor("#222222"))
            pdf.setFont("Helvetica-Bold", 11)
            pdf.drawString(230, y, str(value))

            y = y - 35

        # Academic Details Heading
        pdf.setFillColor(HexColor("#263D35"))
        pdf.setFont("Helvetica-Bold", 15)
        pdf.drawString(50, 420, "Academic Information")

        pdf.setStrokeColor(HexColor("#B6C9BE"))
        pdf.line(50, 405, 545, 405)

        # Academic Details
        academic = [
            ("Course", data[6]),
            ("Address", data[7]),
            ("Status", data[8])
        ]

        y = 375

        for label, value in academic:

            pdf.setFillColor(HexColor("#777777"))
            pdf.setFont("Helvetica", 10)
            pdf.drawString(60, y, label)

            pdf.setFillColor(HexColor("#222222"))
            pdf.setFont("Helvetica-Bold", 11)
            pdf.drawString(230, y, str(value))

            y = y - 45

        # Footer
        pdf.setStrokeColor(HexColor("#B6C9BE"))
        pdf.line(50, 65, 545, 65)

        pdf.setFillColor(HexColor("#777777"))
        pdf.setFont("Helvetica", 9)
        pdf.drawString(50, 45, "Student Management System")

        pdf.drawRightString(545, 45, "Student Profile Report")

        pdf.save()
        pdf_file.seek(0)

        return send_file(
            pdf_file,
            as_attachment=True,
            download_name=f"Student_{data[0]}_Profile.pdf",
            mimetype="application/pdf"
        )

    return redirect("/")


def std_account():
    con=sq.connect("our_student.db")
    cur=con.cursor()
    cur.execute("PRAGMA foreign_keys=ON")
    cur.execute("create table IF NOT EXISTS std_account(std_id INTEGER PRIMARY KEY,password TEXT NOT NULL, FOREIGN KEY(std_id) REFERENCES student(id))")
    con.commit()
    con.close()

std_account()


@app.route("/student_registration",methods=["GET","POST"])
def student_registration():
        if request.method=="POST":
            id=request.form["id"]
            em=request.form["email"]
            ps=request.form["password"]
            confirm_password=request.form["confirm_password"]

            con=sq.connect("our_student.db")
            cur=con.cursor()
            cur.execute("select * from student where id=?",[id])
            data=cur.fetchone()
            
            if data:
                if em == data[2]:
                    if ps == confirm_password:
                        cur.execute("select * from std_account where std_id=?",[id])
                        account=cur.fetchone()

                        if account:
                            result="Account already Registered"
                        else:
                            result="You can create Your Account"
                            hashed_password = generate_password_hash(ps)

                            cur.execute("INSERT INTO std_account(std_id, password) VALUES(?, ?)", [id, hashed_password])

                            con.commit()

                            result = "Account Created Successfully"
                    else:
                        result="password does not match"


                else:
                    result="Student ID and Email do not match"
            else:
                result="student ID does Not Exists"

            con.close()
            return result
            
        return render_template("stud_registration.html")
        
                
@app.route("/student_login",methods=["GET","POST"])
def student_login():
    if request.method=="POST":
        id=request.form["id"]
        em=request.form["email"]
        ps=request.form["password"]

        con=sq.connect("our_student.db")
        cur=con.cursor()
        cur.execute("select * from student where id=? and email=?",[id,em])
        data=cur.fetchone()

        if data:
            cur.execute("select * from std_account where std_id=?",[id])
            account=cur.fetchone()

            if account:
                if check_password_hash(account[1], ps):
                    session["student"] = id

                    return redirect(url_for("student_dashboard"))
                else:
                    result="Incorrect Password"
            else:
                result="Account Not Registered"

        else:
            result="student Id or Email is Incorrect"
        con.commit()
        con.close()
        return result
    return render_template("student_login.html")




#student access
@app.route("/student_dashboard")
def student_dashboard():
    
        if "student" in session:
            return render_template("student_dashboard.html")
        else:
          return redirect(url_for("student_login"))



@app.route("/my_profile")
def my_profile():

    if "student" in session:

        student_id = session["student"]

        con = sq.connect("our_student.db")
        cur = con.cursor()

        cur.execute("select * from student where id=?", [student_id])
        data = cur.fetchone()

        con.close()

        return render_template("student_profile.html", data=data, student_view=True)
    else:
        return redirect(url_for("student_login"))



@app.route("/my_id_card")
def my_id_card():

    if "student" in session:

        student_id = session["student"]

        con = sq.connect("our_student.db")
        cur = con.cursor()

        cur.execute("select * from student where id=?", [student_id])
        data = cur.fetchone()

        con.close()

        return render_template("idcard.html", data=data, student_view=True)

    else:
        return redirect(url_for("student_login"))



@app.route("/my_course")
def my_course():

    if "student" in session:

        student_id = session["student"]

        con = sq.connect("our_student.db")
        cur = con.cursor()

        cur.execute("select * from student where id=?", [student_id])
        data = cur.fetchone()

        con.close()

        return render_template("my_course.html", data=data)

    else:
        return redirect(url_for("student_login"))


@app.route("/change_password", methods=["GET", "POST"])
def change_password():
    if "student" in session:
        result = ""

        if request.method == "POST":
            old = request.form["old_password"]
            new = request.form["new_password"]

            con = sq.connect("our_student.db")
            cur = con.cursor()

            cur.execute("select password from std_account where std_id=?", [session["student"]])
            data = cur.fetchone()

            if check_password_hash(data[0], old):
                cur.execute("update std_account set password=? where std_id=?",
                            [generate_password_hash(new), session["student"]])
                con.commit()
                result = "Password Changed Successfully!"
            else:
                result = "Old Password is Incorrect"

            con.close()

        return render_template("change_password.html", result=result)

    return redirect(url_for("student_login"))


@app.route("/student_logout")
def student_logout():

    session.pop("student", None)

    return redirect(url_for("student_login"))


@app.route("/forgot_student_id", methods=["GET", "POST"])
def forgot_student_id():

    if request.method == "POST":

        em = request.form["email"]

        con = sq.connect("our_student.db")
        cur = con.cursor()

        cur.execute("select id from student where email=?", [em])
        data = cur.fetchone()

        con.close()

        if data:
            return render_template("forgot_student_id.html", student_id=data[0])
        else:
            return "Email ID Not Found"

    return render_template("forgot_student_id.html")

if __name__=="__main__":
    app.run(debug=True)