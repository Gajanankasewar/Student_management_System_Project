###for creating single record

# from reportlab.pdfgen import canvas
# pdf=canvas.Canvas("first.pdf")
# name="janni"
# course="python full stack"
# email="abc@gmail.com"
# pdf.drawString(100,750,"Hello Student")
# pdf.drawString(100,720,f"Name:{name}")
# pdf.drawString(100,690,f"course:{course}")
# pdf.drawString(100,660,f"email:{email}")
# pdf.save()


from reportlab.pdfgen import canvas
pdf=canvas.Canvas("first.pdf")
students=[{'name':'Rahul' ,'course':'python full stack', 'email':'abc@gmail.com'},
          {'name':'janni','course':'web development','email':'janni@gmail.com'}
        ]
y=750

for student in students:
    pdf.drawString(100,y,f"Name:{student['name']}")
    pdf.drawString(100,y-20,f"course:{student['course']}")
    pdf.drawString(100,y-40,f'Email:{student['email']}')

    y-=100

pdf.save()
