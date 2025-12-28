import sys
import json
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

class Question:
    def __init__(self, text="", options=None, correct_answer=None):
        self.text = text
        self.options = options if options else ["", "", "", ""]
        self.correct_answer = correct_answer if correct_answer else 0
    
    def to_dict(self):
        return {
            "question": self.text,
            "options": self.options,
            "correct_answer": self.correct_answer
        }

class QuizApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.questions = []
        self.current_question_index = -1
        self.initUI()
    
    def initUI(self):
        self.setWindowTitle('Quiz Creator - Google Forms Style')
        self.setGeometry(100, 100, 900, 700)
        
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        
        # Title
        title_label = QLabel("Quiz Creator")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; padding: 10px;")
        layout.addWidget(title_label)
        
        # Create tab widget
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
        # Tab 1: Question Entry
        self.create_question_tab(tabs)
        
        # Tab 2: Question List
        self.create_list_tab(tabs)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def create_question_tab(self, tabs):
        """Create the question entry tab"""
        question_tab = QWidget()
        layout = QVBoxLayout(question_tab)
        
        # Question input
        question_group = QGroupBox("Question")
        question_layout = QVBoxLayout()
        self.question_text = QTextEdit()
        self.question_text.setPlaceholderText("Enter your question here...")
        self.question_text.setMaximumHeight(100)
        question_layout.addWidget(self.question_text)
        question_group.setLayout(question_layout)
        layout.addWidget(question_group)
        
        # Options input
        options_group = QGroupBox("Options (Select correct answer)")
        options_layout = QVBoxLayout()
        
        self.option_widgets = []
        self.option_radios = []
        for i in range(4):
            option_widget = QWidget()
            option_hbox = QHBoxLayout(option_widget)
            
            radio = QRadioButton(f"Option {chr(65+i)}")
            radio.toggled.connect(lambda checked, idx=i: self.on_option_selected(idx) if checked else None)
            self.option_radios.append(radio)
            
            line_edit = QLineEdit()
            line_edit.setPlaceholderText(f"Enter option {chr(65+i)}...")
            self.option_widgets.append(line_edit)
            
            option_hbox.addWidget(radio)
            option_hbox.addWidget(line_edit)
            options_layout.addWidget(option_widget)
        
        # Set first option as default
        if self.option_radios:
            self.option_radios[0].setChecked(True)
        
        options_group.setLayout(options_layout)
        layout.addWidget(options_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("Save Question")
        self.save_btn.clicked.connect(self.save_question)
        self.save_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        
        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self.clear_form)
        self.clear_btn.setStyleSheet("background-color: #f44336; color: white; padding: 8px;")
        
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.clear_btn)
        layout.addLayout(button_layout)
        
        # Add spacer
        layout.addStretch()
        
        tabs.addTab(question_tab, "Add Question")
    
    def create_list_tab(self, tabs):
        """Create the question list tab"""
        list_tab = QWidget()
        layout = QVBoxLayout(list_tab)
        
        # List of questions
        self.question_list = QListWidget()
        self.question_list.itemClicked.connect(self.load_question_for_edit)
        layout.addWidget(self.question_list)
        
        # Edit/Delete buttons
        edit_delete_layout = QHBoxLayout()
        
        self.edit_btn = QPushButton("Edit Selected")
        self.edit_btn.clicked.connect(self.edit_selected_question)
        self.edit_btn.setEnabled(False)
        
        self.delete_btn = QPushButton("Delete Selected")
        self.delete_btn.clicked.connect(self.delete_selected_question)
        self.delete_btn.setEnabled(False)
        
        edit_delete_layout.addWidget(self.edit_btn)
        edit_delete_layout.addWidget(self.delete_btn)
        layout.addLayout(edit_delete_layout)
        
        # Export buttons
        export_layout = QHBoxLayout()
        
        self.export_json_btn = QPushButton("Export as JSON")
        self.export_json_btn.clicked.connect(self.export_json)
        self.export_json_btn.setStyleSheet("background-color: #2196F3; color: white; padding: 8px;")
        
        self.export_text_btn = QPushButton("Export as Text")
        self.export_text_btn.clicked.connect(self.export_text)
        self.export_text_btn.setStyleSheet("background-color: #FF9800; color: white; padding: 8px;")
        
        export_layout.addWidget(self.export_json_btn)
        export_layout.addWidget(self.export_text_btn)
        layout.addLayout(export_layout)
        
        # Preview text
        preview_label = QLabel("Preview:")
        layout.addWidget(preview_label)
        
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setMaximumHeight(200)
        layout.addWidget(self.preview_text)
        
        tabs.addTab(list_tab, "Question List")
    
    def on_option_selected(self, index):
        """Handle option selection"""
        self.correct_answer_index = index
    
    def save_question(self):
        """Save the current question"""
        question_text = self.question_text.toPlainText().strip()
        
        if not question_text:
            QMessageBox.warning(self, "Warning", "Please enter a question!")
            return
        
        options = [opt.text().strip() for opt in self.option_widgets]
        
        # Check for empty options
        for i, opt in enumerate(options):
            if not opt:
                QMessageBox.warning(self, "Warning", f"Option {chr(65+i)} cannot be empty!")
                return
        
        # Find correct answer
        correct_answer = 0
        for i, radio in enumerate(self.option_radios):
            if radio.isChecked():
                correct_answer = i
                break
        
        # Create question object
        question = Question(question_text, options, correct_answer)
        
        if self.current_question_index == -1:
            # Add new question
            self.questions.append(question)
            self.question_list.addItem(f"Q{len(self.questions)}: {question_text[:50]}...")
        else:
            # Update existing question
            self.questions[self.current_question_index] = question
            self.question_list.item(self.current_question_index).setText(
                f"Q{self.current_question_index + 1}: {question_text[:50]}..."
            )
            self.current_question_index = -1
        
        self.status_bar.showMessage("Question saved successfully!")
        self.clear_form()
        self.update_preview()
    
    def clear_form(self):
        """Clear the form"""
        self.question_text.clear()
        for widget in self.option_widgets:
            widget.clear()
        if self.option_radios:
            self.option_radios[0].setChecked(True)
        self.current_question_index = -1
        self.save_btn.setText("Save Question")
        self.edit_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)
    
    def load_question_for_edit(self, item):
        """Load question when clicked in list"""
        index = self.question_list.row(item)
        self.edit_btn.setEnabled(True)
        self.delete_btn.setEnabled(True)
    
    def edit_selected_question(self):
        """Edit selected question"""
        items = self.question_list.selectedItems()
        if not items:
            return
        
        index = self.question_list.row(items[0])
        self.current_question_index = index
        question = self.questions[index]
        
        # Load question into form
        self.question_text.setText(question.text)
        for i, widget in enumerate(self.option_widgets):
            widget.setText(question.options[i])
        self.option_radios[question.correct_answer].setChecked(True)
        
        # Switch to edit tab
        self.save_btn.setText("Update Question")
        self.tabWidget().setCurrentIndex(0)
    
    def delete_selected_question(self):
        """Delete selected question"""
        items = self.question_list.selectedItems()
        if not items:
            return
        
        reply = QMessageBox.question(
            self, 'Confirm Delete',
            'Are you sure you want to delete this question?',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            index = self.question_list.row(items[0])
            self.questions.pop(index)
            self.question_list.takeItem(index)
            
            # Update list items text
            for i in range(index, self.question_list.count()):
                question = self.questions[i]
                self.question_list.item(i).setText(
                    f"Q{i+1}: {question.text[:50]}..."
                )
            
            self.status_bar.showMessage("Question deleted!")
            self.update_preview()
    
    def export_json(self):
        """Export questions as JSON"""
        if not self.questions:
            QMessageBox.warning(self, "Warning", "No questions to export!")
            return
        
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save JSON File", "", "JSON Files (*.json)"
        )
        
        if filename:
            if not filename.endswith('.json'):
                filename += '.json'
            
            data = {
                "quiz_title": "My Quiz",
                "questions": [q.to_dict() for q in self.questions]
            }
            
            try:
                with open(filename, 'w') as f:
                    json.dump(data, f, indent=2)
                self.status_bar.showMessage(f"Quiz exported to {filename}")
                QMessageBox.information(self, "Success", f"Quiz exported to {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export: {str(e)}")
    
    def export_text(self):
        """Export questions as formatted text (Google Forms style)"""
        if not self.questions:
            QMessageBox.warning(self, "Warning", "No questions to export!")
            return
        
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Text File", "", "Text Files (*.txt)"
        )
        
        if filename:
            if not filename.endswith('.txt'):
                filename += '.txt'
            
            try:
                with open(filename, 'w') as f:
                    f.write("=" * 60 + "\n")
                    f.write("QUIZ: My Google Forms Style Quiz\n")
                    f.write("=" * 60 + "\n\n")
                    
                    for i, question in enumerate(self.questions, 1):
                        f.write(f"Question {i}: {question.text}\n")
                        f.write("-" * 40 + "\n")
                        
                        for j, option in enumerate(question.options):
                            prefix = "✓" if j == question.correct_answer else "○"
                            f.write(f"{prefix} {chr(65+j)}. {option}\n")
                        
                        f.write("\n")
                
                self.status_bar.showMessage(f"Text exported to {filename}")
                QMessageBox.information(self, "Success", f"Quiz exported to {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export: {str(e)}")
    
    def update_preview(self):
        """Update the preview text"""
        if not self.questions:
            self.preview_text.clear()
            return
        
        preview = ""
        for i, question in enumerate(self.questions, 1):
            preview += f"Q{i}: {question.text}\n"
            for j, option in enumerate(question.options):
                prefix = "✓" if j == question.correct_answer else "○"
                preview += f"  {prefix} {chr(65+j)}. {option}\n"
            preview += "\n"
        
        self.preview_text.setText(preview)
    
    def tabWidget(self):
        """Get the tab widget"""
        return self.centralWidget().layout().itemAt(1).widget()

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Set application style
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(240, 240, 240))
    app.setPalette(palette)
    
    window = QuizApp()
    window.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
