#database setup !!
from datetime import datetime, timezone #bookmark kis time pe save hua hai.
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import ForeignKey

#database ki file ka rasta.(local SQL file)
DATABASE_URL = "sqlite:///./bookmarks.db"

#engine of database. means ek time pe ek hi thread changes kr sakta hai.
engine = create_engine(DATABASE_URL, connect_args={
    "check_same_thread": False
})

#database ka connection sambhalne ke liye. changes ko auto ram se databse mai save na kare  isliye autoflash false hai.
SessionLocal = sessionmaker(autocommit = False, autoflush = False, bind = engine)

#base class jisse hamara model banega.
Base = declarative_base()

class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key = True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    url = Column(String(500), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
                                         #automatic time stamp hai. lmada ki vajah se date time har bookmark ke save hone ke dauran chalta hai

#debugging ke liye hai. database records ko insano ke dekhane layak  banata hai.
    def __repr__(self):
        return f'<Bookmark {self.title}>'


class User(Base):
    __tablename__ = "users" 

    id = Column(Integer,primary_key=True)    
    username = Column(String(100), nullable=False, unique=True)  
    password_hash = Column(String(250), nullable=False)


    def __repr__(self):
        return f'<user {self.username}>'


