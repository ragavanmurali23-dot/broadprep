from models import db

class Subject(db.Model):
    __tablename__ = 'subjects'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    class_level = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    modules = db.relationship('Module', backref='subject', cascade="all, delete-orphan", lazy=True)

class Module(db.Model):
    __tablename__ = 'modules'
    
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    lesson_notes = db.Column(db.Text, nullable=False)
    
    quizzes = db.relationship('Quiz', backref='module', cascade="all, delete-orphan", lazy=True)