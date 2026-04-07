import tkinter as tk
from tkinter import filedialog, messagebox, Label, Entry, Button, StringVar, IntVar
from pathlib import Path
from PyPDF4 import PdfFileReader, PdfFileWriter
import pyttsx3
from speech_recognition import Recognizer, AudioFile
from pydub import AudioSegment
import os


# Global variables
end_pgNo = None
start_pgNo = None
pdfPath = None

# read text from selected pdf
def read():
    global start_pgNo, end_pgNo
    path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if not path:
        return
        
    pdfLoc = open(path, 'rb')
    pdfrder = PdfFileReader(pdfLoc)
    speaker = pyttsx3.init()
    
    start = start_pgNo.get()
    end = end_pgNo.get()
    
    for i in range(start, end+1):
        page = pdfrder.getPage(i)
        txt = page.extractText()
        speaker.say(txt)
        speaker.runAndWait()
        
    pdfLoc.close()
        
        
# create gui 
def pdf_to_audio():        
    global start_pgNo, end_pgNo
    wn1 = tk.Toplevel()
    wn1.title("PDF to audio")
    wn1.geometry('500x400')
    wn1.config(bg="snow3")
    
    start_pgNo = IntVar(wn1)
    end_pgNo = IntVar(wn1)
    
    Label(wn1, text="PDF to audio converter",
          fg='black', font=('Courier', 15)).place(x=60, y=10)
    
    Label(wn1, text="Enter the start and end pages to read. If you want a single page\nplease enter the same page for both start and end:",
          anchor="e", justify=tk.LEFT).place(x=20, y=90)
    
    Label(wn1, text='Start page No.:').place(x=100, y=140)
    startPg = Entry(wn1, width=20, textvariable=start_pgNo)
    startPg.place(x=100, y=170)
    
    Label(wn1, text='End page No.:').place(x=250, y=140)
    endPg = Entry(wn1, width=20, textvariable=end_pgNo)
    endPg.place(x=250, y=170)
    
    Label(wn1, text='Click button below to choose the PDF and start to listen:').place(x=100, y=230)
    
    Button(wn1, text="Click Me", bg='ivory3', font=('Courier', 13), command=read).place(x=230, y=260)
    wn1.mainloop()


def write_text(filename, text):
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Simple text writing - you might want to add more sophisticated formatting
    text_object = c.beginText(40, height - 40)
    text_object.setFont("Helvetica", 12)
    
    # Split text into lines that fit the page
    lines = []
    for line in text.split('\n'):
        while len(line) > 80:  # Adjust based on your needs
            lines.append(line[:80])
            line = line[80:]
        lines.append(line)
    
    for line in lines:
        text_object.textLine(line)
        if text_object.getY() < 40:  # Near bottom of page
            c.drawText(text_object)
            c.showPage()
            text_object = c.beginText(40, height - 40)
            text_object.setFont("Helvetica", 12)
    
    c.drawText(text_object)
    c.save()


def convert():
    global pdfPath
    path = filedialog.askopenfilename(filetypes=[("Audio files", "*.wav *.mp3")])
    if not path:
        return
        
    pdf_loc = pdfPath.get()
    if not pdf_loc:
        messagebox.showerror('Error!', 'Please specify PDF file path')
        return
        
    audioFileName = os.path.basename(path).split('.')[0]  
    audioFileExt = os.path.basename(path).split('.')[1]  
    
    if audioFileExt != 'wav' and audioFileExt != 'mp3':
        messagebox.showerror('Error!', 'Format must be either wav or mp3')
        return
        
    source_file = path
    
    if audioFileExt == "mp3":
        audio_file = AudioSegment.from_file(path, format="mp3")  
        source_file = f"{audioFileName}.wav"
        audio_file.export(source_file, format="wav")
        
    try:
        recog = Recognizer()
        with AudioFile(source_file) as source:
            recog.pause_threshold = 5
            speech = recog.record(source)
            text = recog.recognize_google(speech)
            write_text(pdf_loc, text)
            messagebox.showinfo('Success', 'PDF created successfully!')
    except Exception as e:
        messagebox.showerror('Error!', f'Conversion failed: {str(e)}')
        
    # Clean up temporary file if created
    if audioFileExt == "mp3" and os.path.exists(source_file):
        os.remove(source_file)


def audio_to_pdf():
    global pdfPath
    wn2 = tk.Toplevel()
    wn2.title("Audio to PDF converter")
    wn2.geometry('500x400')
    wn2.config(bg='snow3')
    
    pdfPath = StringVar(wn2) 
    Label(wn2, text='Audio to PDF converter', fg='black', font=("Courier", 15)).place(x=60, y=10)
    
    Label(wn2, text='Enter the PDF file location to save with extension:').place(x=20, y=50)
    Entry(wn2, width=50, textvariable=pdfPath).place(x=20, y=90) 
    
    Label(wn2, text='Choose the audio file (wav or mp3 files only):', fg='black').place(x=20, y=130)
    
    Button(wn2, text='Choose and Convert', bg='ivory3', font=('Courier', 13), command=convert).place(x=150, y=170)
    wn2.mainloop()
    
    
# Main window
wn = tk.Tk()
wn.title("Audio to PDF and PDF to Audio converter")
wn.geometry('700x300')
wn.config(bg='LightBlue1')

Label(wn, text='PDF to Audio and Audio to PDF converter', 
       fg='black', font=('Courier', 15)).place(x=150, y=30)  

Button(wn, text='Convert PDF to Audio', bg='ivory3', 
        font=('Courier', 15), command=pdf_to_audio).place(x=230, y=100)
 
Button(wn, text='Convert Audio to PDF', bg='ivory3', 
        font=('Courier', 15), command=audio_to_pdf).place(x=230, y=170) 

wn.mainloop()
             
            












