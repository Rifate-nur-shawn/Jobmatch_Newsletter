import docx

doc = docx.Document()
doc.add_heading('John Doe', 0)
doc.add_paragraph('Email: john.doe@example.com')
doc.add_heading('Experience', level=1)
doc.add_paragraph('Senior Python Developer at Tech Corp (2020-Present)')
doc.add_paragraph('Implemented REST APIs using FastAPI and Flask.')
doc.add_paragraph('Managed PostgreSQL databases and Redis caches.')
doc.add_heading('Skills', level=1)
doc.add_paragraph('Python, Django, FastAPI, SQL, Docker, Kubernetes, AWS')
doc.save('dummy_cv.docx')
print("dummy_cv.docx created")
