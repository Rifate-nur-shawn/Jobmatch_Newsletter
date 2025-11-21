import docx

doc = docx.Document()
doc.add_heading('Jane Smith', 0)
doc.add_paragraph('Email: jane.frontend@example.com')
doc.add_heading('Experience', level=1)
doc.add_paragraph('Senior Frontend Engineer at Web Solutions (2019-Present)')
doc.add_paragraph('Built responsive UI using React and TypeScript.')
doc.add_paragraph('Optimized performance for high-traffic landing pages.')
doc.add_heading('Skills', level=1)
doc.add_paragraph('JavaScript, TypeScript, React, CSS, HTML, Webpack, UI/UX')
doc.save('frontend_cv.docx')
print("frontend_cv.docx created")
