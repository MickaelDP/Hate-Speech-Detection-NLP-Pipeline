#! /usr/bin/env python3

"""********************************************************************************************************************************************************
 * FILE          :  analyseur.py
 * ROLE          :  Analysis engine for Hate-Speech-Detection-NLP-Pipeline
 * VERSION       :  2024 Refactor from Victor Matalonga (Original: June 2022 from Victor Matalonga)
 ********************************************************************************************************************************************************"""


"""
analyseur.py: Tweet analysis module.

This module provides a Graphical User Interface (GUI) to input database connection 
credentials and features control buttons to start and stop the analysis process.

During analysis, the database is queried for unanalysed messages. These are processed 
by the model, and the database is updated accordingly:
- The 'haineux' (hateful) field is set to true or false.
If a message is flagged as hateful:
- Entries are added to the 'mot_clé' (keyword) table based on detected hate keywords.
- An entry is added to the 'possede' (possesses) table according to the hate category.
"""

from torch import device, no_grad, argmax
from torch.cuda import is_available
from torch.nn.functional import softmax
from transformers import CamembertTokenizer, CamembertForSequenceClassification
import psycopg2
import sys, os, time

from PyQt5.QtCore import (QObject, pyqtSignal, QThread)
from PyQt5.QtWidgets import QApplication, QWidget, QGridLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QFrame, QMessageBox


class MainWindow(QWidget):
    """Class representing the main window of the analysis module."""
    CONF_FILENAME = "db.conf"
    start_analyse = pyqtSignal()
    
    def __init__(self):
        """Constructor for the MainWindow class."""
        super().__init__()

        self.setWindowTitle("Analyseur")

        self.layout = QVBoxLayout(self)
        self.db_layout = QGridLayout()
        self.bt_layout = QHBoxLayout()
        self.line = QFrame()
        self.line.setFrameShape(QFrame.HLine)
        self.line.setFrameShadow(QFrame.Sunken)
        self.label = QLabel("L'analyseur est prêt à être lancé.", self)
        
        self.layout.addLayout(self.db_layout)
        self.layout.addWidget(self.line)
        self.layout.addWidget(self.label)
        self.layout.addLayout(self.bt_layout)

        self.conf = self.load_config(self.CONF_FILENAME)
        self.hostname = self.conf.get("hostname")
        self.db_name = self.conf.get("db_name")
        self.user_name = self.conf.get("user_name")
        self.user_pw = self.conf.get("user_pw")

        self.ql_hostname = QLineEdit(self.hostname, self)
        self.ql_db_name = QLineEdit(self.db_name, self)
        self.ql_user_name = QLineEdit(self.user_name, self)
        self.ql_user_pw = QLineEdit(self.user_pw, self)

        self.apply_bt = QPushButton("Appliquer")
        
        self.db_layout.addWidget(QLabel("Nom d'hôte"), 0, 0)
        self.db_layout.addWidget(QLabel("Nom de la base de données"), 1, 0)
        self.db_layout.addWidget(QLabel("Nom d'utilisateur"), 2, 0)
        self.db_layout.addWidget(QLabel("Mot de passe utilisateur"), 3, 0)
        self.db_layout.addWidget(self.ql_hostname, 0, 1)
        self.db_layout.addWidget(self.ql_db_name, 1, 1)
        self.db_layout.addWidget(self.ql_user_name, 2, 1)
        self.db_layout.addWidget(self.ql_user_pw, 3, 1)
        self.db_layout.addWidget(self.apply_bt, 4, 1)

        self.start_bt = QPushButton("Lancer l'analyse")
        self.stop_bt = QPushButton("Stopper l'analyse")

        self.bt_layout.addWidget(self.start_bt)
        self.bt_layout.addWidget(self.stop_bt)

        self.apply_bt.clicked.connect(self.apply)
        self.start_bt.clicked.connect(self.analyse)
        self.stop_bt.clicked.connect(self.stop_analyse)

        self.conn = None 
        
        self.analyse_thread = QThread()
        self.analyser = Analyser()
        self.analyser.moveToThread(self.analyse_thread)

        self.analyser.analyse_finished.connect(self.print_end_msg)
        self.start_analyse.connect(self.analyser.analyse)
        self.analyse_thread.start()

        
    def load_config(self, file):
        """
        Loads configuration data, specifically database credentials.
        
        Args:
            file: Path to the configuration file.
        Returns:
            Dictionary containing configuration keys and values.
        """
        dic = {}
        try:
            with open(file, "r") as f:
                lines = f.read().splitlines()
                for line in lines:
                    line = line.split('\t')
                    try:
                        dic[line[0]] = line[1]
                    except IndexError:
                        print("Missing information for field {}".format(line))
                        dic[line[0]] = ""
        except FileNotFoundError:
            print("Configuration file not found.")
            sys.exit(1)
        return dic

    def save_config(self):
        """Saves configuration data to CONF_FILENAME."""
        with open(self.CONF_FILENAME, "w") as f:
            for key, val in self.conf.items():
                f.write("{}\t{}\n".format(key, val))

    def db_connect(self, host, db, user, pw):
        """
        Establishes and returns a connection to the database.
        
        Args:
            host (str): Database hostname.
            db (str): Name of the database.
            user (str): Database username.
            pw (str): User password.
            
        Returns:
            psycopg2.extensions.connection: A connection object to the database,
            or None if the connection fails.
        """
        try:
            c = psycopg2.connect(
                "host={} dbname={} user={} password={}".format(
                    host,
                    db,
                    user,
                    pw))
        except (psycopg2.errors.ConnectionException, 
                psycopg2.errors.SqlclientUnableToEstablishSqlconnection, 
                psycopg2.OperationalError, 
                SyntaxError):
            #sys.exit(2) #Connection Failed
            c = None
        return c

    def apply(self):
        """
        Applies and validates the entered database credentials.
        If connection succeeds, prompts to save to config file.
        """
        host = self.ql_hostname.text()
        db = self.ql_db_name.text()
        user = self.ql_user_name.text()
        pw = self.ql_user_pw.text()
        c = self.db_connect(host, db, user, pw)
        if (not c):
            QMessageBox.warning(self,
                                "Connection Failed",
                                "La connexion à la base de données à échoué, "
                                "Database connection failed. Credentials will not be saved. ")
        else:
            ret = QMessageBox.question(self,
                                       "Old credentials will be overwritten. Continue?",
                                       QMessageBox.Yes | QMessageBox.No,
                                       QMessageBox.No)
            if (ret == QMessageBox.Yes):
                self.hostname = host
                self.db_name = db
                self.user_name = user
                self.user_pw = pw
                self.conf["hostname"] = host
                self.conf["db_name"] = db
                self.conf["user_name"] = user
                self.conf["user_pw"] = pw
                self.save_config()

    def analyse(self):
        """Slot to trigger the analysis process."""
        if (self.analyser.analyse_running):
            return
        self.analyser.analyse_running = True
        self.conn = self.db_connect(self.hostname, self.db_name, self.user_name, 
                               self.user_pw)
        if (not self.conn):
            QMessageBox.warning(self,
                                "Connection Failed",
                                "Could not start analysis..")
            return
        self.analyser.set_conn(self.conn)
        self.label.setText("Analysis in progress...")
        self.start_analyse.emit()  
        
    def stop_analyse(self):
        """Slot to stop the ongoing analysis."""
        self.analyser.control["Continue"] = False
        self.analyse_running = False
        self.label.setText("Analysis stopped.")

        
    def print_end_msg(self):
        """Displays completion message when database is fully processed."""
        self.label.setText("Analysis stopped.")
        QMessageBox.information(self,
                                "Analysis Completed",
                                "All messages in the database have been labeled.")
        

class Analyser(QObject):
    """
    Class containing core analysis logic.
    Separated for execution in a dedicated QThread.
    """
    
    analyse_finished = pyqtSignal()
    
    def __init__(self):
        super(Analyser, self).__init__()
        self.conn = None
        self.cur = None
        self.type_codes = None
        self.kw = None
        self.control = { "Continue" : True }
        self.analyse_running = False
        
        base_path = os.path.abspath(".")
        path = os.path.abspath(os.path.join(base_path, "models/final_model"))
        # Charger le modèle.
        self.tokenizer = CamembertTokenizer.from_pretrained(path, do_lowercase=False)
        self.classifier = CamembertForSequenceClassification.from_pretrained(path)
        self.device = device('cuda') if is_available() else device('cpu')
        self.classifier.to(self.device)

    def set_conn(self, conn):
        """Setter for the database connection."""
        self.conn = conn
    
    def analyse(self):
        """Core analysis loop."""
        self.cur = self.conn.cursor()
        self.get_type_codes()
        self.get_kw()
        self.control["Continue"] = True
        while(self.control["Continue"]):
            self.cur.execute("SELECT id, contenu FROM messages WHERE haineux IS NULL ORDER BY id LIMIT 100")
            resp = self.cur.fetchall()
            self.parse_resp(resp)
            self.conn.commit()
        self.cur.close()
        self.conn.close()
        self.analyse_running = False
            
    def parse_resp(self, resp):
        """Handles the response from the database query."""
        if (len(resp) == 0):
            self.control["Continue"] = False
            self.analyse_finished.emit()
            #time.sleep(10)
        else:
            for msg_id, msg in resp:
                self.parse_msg(msg_id, msg)
                    
    def parse_msg(self, msg_id, msg):
        """Processes an individual message for prediction and metadata logging."""
        label = self.predict(msg)
        if label == 'normal':
            self.set_hateful(msg_id, "false")
        else:
            self.set_hateful(msg_id, "true")
            self.set_type(msg_id, self.type_codes[label])
            self.parse_kw(msg_id, msg)
            
    def parse_kw(self, msg_id, msg):
        """Checks for predefined hate keywords in the message."""
        for kw_id, kw in self.kw:
            if kw in msg:
                self.set_kw(msg_id, kw_id)
                    
    def set_hateful(self, msg_id, val):
        """Updates the 'haineux' field in the messages table."""
        self.cur.execute("update messages set haineux=%s where id=%s;", (val, msg_id))
        
    def set_type(self, msg_id, type_id):
        """Inserts entry into the 'possede' table."""
        self.cur.execute("insert into possede values (%s, %s);", (msg_id, type_id))
        
    def set_kw(self, msg_id, kw_id):
        """Inserts entry into the 'contient' table."""
        self.cur.execute("insert into contient values (%s, %s)", (msg_id, kw_id))
    
    def predict(self, phrase):
        """Predicts the label for a given message using CamemBERT."""s
        enc = self.tokenizer(phrase, padding=True, truncation=True, max_length=512,
                             return_tensors='pt')
        enc.to(self.device)
        with no_grad():
            outp = self.classifier(**enc)
        pred = softmax(outp.logits, dim=1)
        plabels = argmax(pred, dim=1)
        lab = plabels[0]
        if lab == 0:
            slab = "validisme" 
        elif lab == 1:
            slab = "homophobie"
        elif lab == 2:
            slab = "sexisme"
        elif lab == 3:
            slab = "normal"
        elif lab == 4:
            slab = "racisme"
        return slab
            
    def get_type_codes(self):
        """Retrieves IDs associated with hate types from the database."""
        self.type_codes = {}
        self.cur.execute("SELECT * FROM type")
        for t in self.cur:
            self.type_codes[t[1]] = t[0]
    
    def get_kw(self):
        """Retrieves keyword IDs from the 'mot_clé' table."""
        self.cur.execute("SELECT * FROM mot_clé")        
        self.kw = self.cur.fetchall()
    
    
if __name__ == '__main__':
    app = QApplication([])
    main_window = MainWindow()
    main_window.show()
    app.exec()
