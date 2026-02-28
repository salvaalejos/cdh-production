import openpyxl

excel_book = openpyxl.Workbook()
sheet = excel_book.active

data = [
    ('Nombre', 'Edad', 'Compañia','Chaqueton'),
    ('Pepe', 15, 'Google', 0),
    ('Angela', 18, 'Amazon', 1),
    ('José', 25, 'Microsoft', 0),
    ('Promedio edad', '=PROMEDIO(B2:B3)','XD',0)
]

for index, row in enumerate(data):
    sheet[f'A{index+1}']=row[0]
    sheet[f'B{index+1}']=row[1]
    sheet[f'C{index+1}']=row[2]
    sheet[f'D{index+1}']=row[3]

longitud=len(data[0])

print(longitud)
excel_book.save('excel_de_prueba1.xlsx')