from PyQt5.QtWidgets import *
from PyQt5.QtWidgets import QApplication ,QWidget ,QInputDialog ,QLineEdit ,QFileDialog
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from os import path
import random
import os
import sys
from PIL import Image, ImageDraw, ImageFont
import pandas as pd
from main2 import Ui_MainWindow
import cv2
import pytesseract
from rapidfuzz import fuzz
import json



class mainapp(QMainWindow,Ui_MainWindow):

    def __init__(self, parent=None):
        super(mainapp, self).__init__(parent)
        QMainWindow.__init__(self)
        self.setupUi(self)

        self.tabWidget.setCurrentIndex(0)

        self.userx = 0

        self.L_Excel_B.clicked.connect(self.LOAD_Excel)
        self.L_Image_B.clicked.connect(self.LOAD_Image)
        self.L_Temp_B.clicked.connect(self.LOAD_template)
        self.Start_B.clicked.connect(self.edit_img)
        self.preview_B.clicked.connect(self.preview)
        self.loginbutton.clicked.connect(self.login)
        self.tabWidget.tabBar().hide()

        self.statusbar.showMessage("تم التصميم بواسطة المهندس : عبدالرازق الصياد  01021897682  ")
            # Example: assume you named your QGraphicsView as 'graphicsView'
        self.scene = QGraphicsScene()
        self.graphicsView.setScene(self.scene)

        # Optional: better UX
        self.graphicsView.setDragMode(self.graphicsView.ScrollHandDrag)

        


    def load_image(self, path):
        self.scene.clear()

        pixmap = QPixmap(path)
        self.scene.addPixmap(pixmap)

        rect = QRectF(pixmap.rect())

        self.scene.setSceneRect(rect)
        self.graphicsView.fitInView(rect, Qt.KeepAspectRatio)


    def login(self):
        username = self.username.text()
        password = self.password.text()

        if not username or not password:
            self.show_error_message("قم بكتابة إسم المستخدم وكلمة المرور")
            return

        if username == "admin" and password == "pass":
            self.show_error_message("  << تم تسجيل الدخول بنجاح >> ")
            self.tabWidget.setCurrentIndex(1)
            self.username.clear()
            self.password.clear()
            return

        self.show_error_message("إسم المستخدم وكلمة المرور غير صحيح")

    # def rand(self):
    #     # Generate a list of digits from 0 to 9
    #     digits = list(range(10))
    #     # Shuffle the list to randomize the order
    #     random.shuffle(digits)
    #     # Take the first 4 digits from the shuffled list to form a 4-digit number
    #     random_number = ''.join(map(str, digits[:4]))
    #     return random_number



    def show_error_message(self, message):
        msg_box = QMessageBox(self)
        msg_box.setStyleSheet("background-color: #F8F5E4;color:#141E46")
        msg_box.setIcon(QMessageBox.Warning)
        msg_box.setWindowTitle("#Abo_3BD0 #")
        msg_box.setText(message)
        msg_box.exec_()

    def LOAD_Excel(self):
        global excel_file
        global headers
        global row_data
        filename, _ = QFileDialog.getOpenFileName(self)
        excel_file = filename
        if excel_file.endswith(".xlsx"):
            
            self.show_error_message("File Loaded Successfully")
            df = pd.read_excel(excel_file)
            headers = [col.strip().lower() for col in df.columns]
            if df.empty:
                self.show_error_message("Excel file is empty")
            else:
                row = df.iloc[0]
                # Normalize column names
                row_data = {col.lower(): str(row[col]) for col in df.columns}
        else:
            self.show_error_message("Please Choose another file type .Xlsx")
            self.LOAD_Excel()
    

    def LOAD_Image(self):
        global cert_img
        filename, _ = QFileDialog.getOpenFileName(self,"OPENFILENAME Image")
        cert_img = filename
        self.show_error_message("Image has been Loaded Successfully")

    def LOAD_template(self):
        global temp_img
        filename, _ = QFileDialog.getOpenFileName(self,"OPENFILENAME Image")
        temp_img = filename
        
        self.show_error_message("template has been Loaded Successfully")

    def resource_path(self,relative_path):
        """ Get absolute path to resource, works for dev and for PyInstaller """
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)
    

    
#detect positions of headers in the template image using OCR and fuzzy matching

    def detect_positions(self, temp_img, headers, fuzzy_threshold=85):
        global positions
        img = cv2.imread(temp_img)
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        data = pytesseract.image_to_data(rgb, output_type=pytesseract.Output.DICT)

        words = [w.strip().lower() for w in data['text']]
        n = len(words)

        positions = {}

        for header in headers:
            header_parts = header.split()
            h_len = len(header_parts)

            for i in range(n - h_len + 1):
                match = True

                for j in range(h_len):
                    word = words[i + j]

                    # fuzzy match to handle OCR errors
                    if fuzz.ratio(word, header_parts[j]) < fuzzy_threshold:
                        match = False
                        break

                if match:
                    x = data['left'][i]
                    y = data['top'][i]

                    w = sum(data['width'][i + j] for j in range(h_len))
                    h = max(data['height'][i + j] for j in range(h_len))

                    positions[header] = (x, y, w, h)
                    break
        with open("positions.json", "w") as f:
            json.dump(positions, f, indent=4)



    # def save_positions(self, positions, path="positions.json"):
    #     with open(path, "w") as f:
    #         json.dump(positions, f, indent=4)

    def load_positions(self, path="positions.json"):
        with open(path) as f:
            return json.load(f)

    def get_font_path(self,font_family):
        base_dirs = [
            "/usr/share/fonts/truetype",
            os.path.expanduser("~/.fonts")
        ]
        font_path = "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf"
        name = font_family.lower().replace(" ", "")

        for base in base_dirs:
            for root, _, files in os.walk(base):
                for f in files:
                    fname = f.lower()

                    if name in fname and fname.endswith(".ttf"):
                        return os.path.join(root, f)
        return font_path

        
                    
    def preview(self):
     
        self.detect_positions(temp_img, headers)

        # ---------------------------
        # 1. Load positions
        # ---------------------------
        with open("positions.json", "r") as f:
            saved_positions = json.load(f)

        # Normalize keys
        saved_positions = {k.lower(): v for k, v in saved_positions.items()}


        # ---------------------------
        # 3. Load image and draw text
        # ---------------------------
        img = Image.open(cert_img).convert("RGB")
        width, height = img.size
        draw = ImageDraw.Draw(img)
        qfont = self.fontComboBox.currentFont()
        font_family = qfont.family()
        font_path = self.get_font_path(font_family)
        print(f"Using font: {font_path}")

        # Load font (adjust path if needed)
        # font_path = f"/usr/share/fonts/truetype/ubuntu/.ttf"
        for key, value in row_data.items():
            if key in saved_positions:
                x, y, w, h = saved_positions[key]

                # 👉 Write text slightly right of label (important)
                font = ImageFont.truetype(font_path, size = h)
                draw.text((x, y), value, fill="black", font=font)

        # Save temp output
        output_path = "preview_output.png"
        img.save(output_path)

        # ---------------------------
        # 4. Display in QGraphicsView
        # ---------------------------
        self.load_image(output_path)




# -------- HELPER: SAFE FOLDER NAME --------
    def safe_name(self,text):
        return str(text).strip().replace("/", "-").replace("\\", "-")


    def get_position(self, img_width, img_height, text_width, text_height, position):
     
        # If needed (Linux usually auto-detected)
        # pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"
        img = cv2.imread(temp)

        # Convert to RGB (important for pytesseract)
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # Get OCR data
        data = pytesseract.image_to_data(rgb, output_type=pytesseract.Output.DICT)

        positions = {}

        for i, word in enumerate(data['text']):
            word_clean = word.strip().lower()

            if word_clean == "name":
                positions["name"] = (
                    data['left'][i],
                    data['top'][i],
                    data['width'][i],
                    data['height'][i]
                )
            if word_clean == "track":
                positions["track"] = (
                    data['left'][i],
                    data['top'][i],
                    data['width'][i],
                    data['height'][i]
                )
        print("Detected Positions:", positions)


    def edit_img(self):
        # Open excel file
        try:
            base_output_folder = "certificates"

            # -------- CREATE BASE FOLDER --------
            os.makedirs(base_output_folder, exist_ok=True)

            # # font_path1 = self.resource_path('fonts/GOTHICB_0.TTF')
            # # font_path2 = self.resource_path('fonts/GOTHICB_0.TTF')
            

            font_path = "/usr/share/fonts/truetype/ubuntu/Ubuntu-BI.ttf"

            name_position = (877, 600)
            score_position = (942, 955)
            studentID_position = (927, 1018)
            track_position = (877, 770)
            period_position = (877, 850)

            name_font_size = 60
            score_font_size = 40
            studentID_font_size = 25
            track_font_size = 55
            period_font_size = 30

            # -------- LOAD DATA --------
            data = pd.read_excel(excel_file)

            # -------- LOAD FONTS --------
            name_font = ImageFont.truetype(font_path, size=name_font_size)
            score_font = ImageFont.truetype(font_path, size=score_font_size)
            studentID_font = ImageFont.truetype(font_path, size=studentID_font_size)
            track_font = ImageFont.truetype(font_path, size=track_font_size)
            period_font = ImageFont.truetype(font_path, size=period_font_size)
            print("Starting certificate generation...\n")

            for track in data["track"].unique():
                os.makedirs(os.path.join(base_output_folder, self.safe_name(track)), exist_ok=True)

            # -------- PROCESS CERTIFICATES --------
            for i, row in data.iterrows():

                name = self.safe_name(row["Name"])
                #score = str(row["Score"])
                #studentID = str(row["studentID"])
                track = self.safe_name(row["track"])
                # convert to datetime (safe)
                #from_date = pd.to_datetime(row["From"]).strftime("%d/%m/%Y")
                #to_date = pd.to_datetime(row["To"]).strftime("%d/%m/%Y")
                #period = f"From {from_date} To {to_date}"
                # Create track folder
                track_folder = os.path.join(base_output_folder, track)

                # open template
                img = Image.open(cert_img)

                draw = ImageDraw.Draw(img)

                # write text
                draw.text(name_position, name, font=name_font, fill=(26, 26, 29), anchor="mm")
                #draw.text(score_position, score, font=score_font, fill=(26, 23, 29))
                #draw.text(studentID_position, studentID, font=studentID_font, fill=(26, 23, 29))
                draw.text(track_position, track, font=track_font, fill=(191, 143, 0), anchor="mm")
                #draw.text(period_position, period, font=period_font, fill=(26, 23, 29), anchor="mm")
                # Save the edited image
                # output path
                output_file = os.path.join(track_folder, f"{name}.pdf")

                img.save(output_file)
            self.show_error_message("Data have Completed")
        except Exception as error:
            self.show_error_message(f"Error occurred: {error}")



def main():
    app = QApplication(sys.argv)
    window = mainapp()
    # window.setFixedSize(780,350)
    window.show()
    app.exec_()


if __name__ == '__main__':
    main()
