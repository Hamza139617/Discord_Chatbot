from sqlalchemy import create_engine, Integer, String, Text, Date, Column, ForeignKey, CheckConstraint
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import date
from datetime import datetime


# database configuration 

engine = create_engine('postgresql+psycopg://postgres:YOUR_DATABASE_PASSWORD_HERE@localhost:5432/Bug_Data', echo=False)
Base = declarative_base()

class Bug(Base):



    __tablename__ = 'bug_report'

    __table_args__ = (
        CheckConstraint(
            "status IN ('Open', 'In Progress', 'Resolved', 'Closed')"
        ),
        CheckConstraint(
            "severity IN ('Low', 'Medium', 'High', 'Critical')"
        ),
    )


    bug_id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default='Open')
    severity = Column(String(20), nullable=False, default='Medium')
    reported_by = Column(String(255), nullable=False)
    reported_at = Column(Date, nullable=False, default=date.today)

Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)


def showTable():
    
    session = Session()

    try:
        result = session.query(Bug).all()
        return result
    finally:
        session.close()




def insert_bug(**kwargs):

    """
    function for inserting the bug data into the bug database
    """

    session = Session()

    date_string = kwargs["reported_at"]
    date_object = datetime.strptime(
        date_string,
        "%d/%m/%Y"
    ).date()



    new_bug = Bug(
        bug_id = kwargs["bug_id"],
        title = kwargs["title"],
        description = kwargs["description"],
        status = kwargs["status"],
        severity = kwargs["severity"],
        reported_by = kwargs["reported_by"],
        reported_at = date_object
    )

    session.add(new_bug)
    session.commit()
    session.close()


def update_bug(id):

    """
    function for deleting the bug
    """

    session = Session()

    session.query(Bug).filter(Bug.bug_id == id).delete()

    session.commit()
    session.close()

    

def update_bug_status(id, status):
    """
    function for updating the bug status
    """
    
    session = Session()

    session.query(Bug).filter(Bug.bug_id == id).update({'status':status})
    session.commit()
    session.close()

