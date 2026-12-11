#fastapi & jinja2 ko aaps mai jodenge...

from fastapi import FastAPI, Request,Depends, Form
from fastapi.responses import RedirectResponse 
from fastapi.templating import Jinja2Templates
from model import Base, engine, SessionLocal, Bookmark, User
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi.staticfiles import StaticFiles
from urllib.parse import quote
from passlib.context import CryptContext

#pswd hashing
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

#paswd hashing setUp
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


#auto database table create ho jayegi.
Base.metadata.create_all(bind = engine)

#fast api initiate.
app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

# jinja2 templates ko configur krna.
# all html page in templates folder.
templates = Jinja2Templates(directory = "templates")

#Dependency Injection. ye databse connection ko kholta and band krta h.
def get_db():
    db = SessionLocal()
    try:
          yield db
    finally:
           db.close()

#homepage route.
@app.get("/")
def read_root(request: Request,msg: str = None ,db: Session = Depends(get_db)):
    try:
      bookmarks = db.query(Bookmark).order_by(Bookmark.id.desc()).all()
      #html file ko render krna ya dikhana.

    except SQLAlchemyError as e:
     print(f"Database Fetch Error: {e}")
     bookmarks = [ ]
     msg = "facing problem to load data from database."
    print("request is sent")
    if not msg:
      msg = "Welcome to Bookmark store & fill your life with happiness!"

    return templates.TemplateResponse(request, name = "home.html",context = {
            "request": request,
            "bookmarks": bookmarks,
            "msg": msg,
        })

# form data collection.
@app.post("/add")
def add_bookmark(title:str = Form(...), url : str = Form(...), notes :str = Form(None),db: Session = Depends(get_db)):
    #input validation format check krna.
    title = title.strip()
    url = url.strip()

    if not url.startswith(("http://","https://")):
        url = "https://" + url  #useer url ko valide url banana.

    try:    
        #new bookmark objecct.
        new_bookmarks = Bookmark(title=title, url=url, notes=notes)

        #database mai save karo.
        db.add(new_bookmarks)
        db.commit()
        db.refresh(new_bookmarks)

        return RedirectResponse(url="/", status_code= 303)  

    except SQLAlchemyError as e:
        db.rollback()
        print(f"database insert error: {e}")
        error_msg = quote("Could not save book mark. Database error.")
        return RedirectResponse(url=f"/?msg={error_msg}", status_code=303)

    except Exception as e:
        print(f"Unexpected Error: {e}")
        error_msg = quote("Something went wrong please try again")
        return RedirectResponse(url=f"/?msg={error_msg}", status_code=303)


#deletion route
@app.post("/delete/{bookmark_id}")
def delete_bookmark(bookmark_id:int, db: Session = Depends(get_db)):

  try:
        #search that id one bookmark.
        bookmark = db.query(Bookmark).filter(Bookmark.id == bookmark_id).first()
        if bookmark:
            db.delete(bookmark)
            db.commit()
        return RedirectResponse(url="/", status_code=303)  
  except SQLAlchemyError as e:
      db.rollback()
      print(f"database delete error: {e}")
      return RedirectResponse (url="/", status_code=303)

  except Exception as e:
      print(f"Unexpected Delete Error :{e}")
      return RedirectResponse(url="/", status_code=303)


# sign up route
@app.get("/signup")
@app.get("/register")
def get_signup(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='register.html',
        context={'request':request}
    )

#after form submission we need to save data.
@app.post("/register")
def resiter_user(  
    username: str = Form(...),
    email:str = Form(...),
    password:str = Form(...),
    confirm_password:str = Form(...),
    db: Session = Depends(get_db)
 ):
    username = username.strip()
    email = email.strip().lower()

    #pswd check
    if password != confirm_password:
        error_msg = quote("Passwords do not match!")
        return RedirectResponse(url=f"/register?msg={error_msg}", status_code=303)

    try: 
        #what if email and name is already registered.
        existing_user = db.query(User).filter(
            (User.email == email)| (User.username == username)
        ).first()

        if existing_user:
            error_msg = quote("username and email already registered!!")
            return RedirectResponse(url=f"/register?msg={error_msg}", status_code=303)

        #password hashed and saved in databse.
        hashed_pwd = hash_password(password)
        new_user = User(username=username, email=email, password=hashed_pwd)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        #redirect in login page
        success_msg = quote("Account created successfully! please login.")
        return RedirectResponse(url=f"/login?msg={success_msg}", status_code=303)

    except SQLAlchemyError as e:
        db.rollback()
        print(f"registeration error : {e}")
        error_msg = quote("Database error occured during signup.")
        return RedirectResponse(url=f"/register?msg={error_msg}", status_code=303)


# routing for login page.



    
    


    




if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0" , port=8000)
      