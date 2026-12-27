# Importing Modules

import mysql.connector as ms 
import random

feed=0

# Estabishing connection to MySQL and creating tables 
con=ms.connect(user='root',passwd='husain@1234',host='localhost',database="hotel") 
cur=con.cursor()
cur.execute('create table if not exists employee(ID char(6) primary key,code char(6),name varchar(40),status varchar(10),post varchar(40),contact int,mail varchar(60))')

cur.execute('create table if not exists accounts(username varchar(30) primary key,password varchar(30),mail varchar(60))')

cur.execute('create table if not exists menu(ID char(6) primary key,item varchar(40),price int)')
cur.execute('create table if not exists feedback(Serial int,Feedback varchar(30))')


#Functions

def checkcustomer(user,password=None):
    if password==None:
        cur.execute("select * from accounts where username=’{}’".format(user))

    else:
        cur.execute("select * from accounts where username='{}' and password='{}'".format(user,password))
        return cur.fetchone()

def checkemp(id,code=None): 
    if code==None:
        cur.execute("select * from employee where ID='{}'".format(id)) 
        return cur.fetchone()
    else:
        cur.execute("select * from employee where ID='{}' and code='{}'".format(id,code))
    return cur.fetchone()



# Start of code

print(''' Welcome to Gilbert's Restaurant

A magical place for kids and grown-ups where fun and fantasy comes to life''')

while True:
    print()
    a=int(input('''Enter an option:
    1)Customer Login
    2)Sign Up
    3)Staff Login
    4)More about Gilbert's Restaurant
    5)Feedback
    6)Exit Menu
    '''))
    
    print()
    if a==1:
        attempt=0
        while True:
            user=input("Enter username")
            password=input("Enter password")
            check=checkcustomer(user,password)
            if check==None:
                print("Username does not exist")
                attempt+=1
                if attempt>3:
                    break
                continue
            else:
                print("Welcome to our Hotel",check[0],"!")
                status='Customer'
                break
        while 3<attempt and attempt<7:
            if attempt>3:
                fpass=input("Did you forget your password?(y/n)")
                if fpass=='y':
                    while True:
                        newpass=input("Enter new password")
                        caps=sepchr=num=0
                        for i in newpass:
                            if newpass.isdigit():
                                num+=1
                            elif newpass.isupper():
                                caps+=1
                            elif not newpass.isalpha():
                                sepchr+=1
                        
                        if newpass.isspace():
                            print("Enter password without space")
                            continue
                        elif caps<1 or sepchr<1 or num<1:
                            print("Password must contaon atleast one uppercase character , number and a special character ")
                            continue
                        elif len(newpass)<6:
                            print("Your password must contain atleast 6 characters")
                            continue
                        elif len(newpass)>20:
                            print("Your password must not exceed the limit of 20 characters")
                            continue
                        
                        cur.execute("update accounts set password='{}' where username='{}'".format(newpass,user))
                        con.commit()
                        
                        user=input("Enter username")
                        password=input("Enter password")
                        check=checkcustomer(user,password)
                        if check==None:
                            break
                        else:
                            print("Welcome to our hotel",check[0],"!")
                            status='Customer'
                        break
                else:
                    user=input("Enter username")
                    password=input("Enter password")
                    check=checkcustomer(user,password)
                    if check==None:
                        break
                    else:
                        print("Welcome to our hotel",check[0])
                        status='Customer'
                        attempt=100

        while status=="Customer":
          ko=int(input("""Choose:
    1)Change username
    2)Change password
    3)Delete account
    4)Order Items
    5)Check Total Bill
    6)Clear Bill
    7)Confirm Order
    8)Quit"""))
    
          if ko==1:
             user=input("Enter old username")
             newuser=input("Enter new username")
             if len(newuser)<6:
               print("Username must contain atleast 6 characters")
               continue
             elif len(newuser)>30:
               print("Username exceeds limit of 30 characters")
               continue
             cur.execute("update accounts set username='{}' where username='{}'".format(newuser,user))
             con.commit()
    
          elif ko==2:
             newpass=input("Enter new password")
             user=input("Enter username")
             if len(newpass)<6:
               print("Password must contain atleast 6 characters")
               continue
             elif len(newpass)>30:
               print("Password exceeds limit of 30 characters")
               continue
             caps=sepchr=num=0
             for i in newpass:
               if i.isdigit():
                 num+=1
               elif i.isupper():
                 caps+=1
               elif not i.isalpha():
                 sepchr+=1
                        
             if newpass.isspace():
               print("Enter password without space")
               continue
             elif caps<1 or sepchr<1 or num<1:
               print("Password must contain atleast one uppercase character , number and a special character ")
               continue
        
             cur.execute("update accounts set password='{}' where username='{}'".format(newpass,user))
             con.commit()
         
          elif ko==3:
            user=input("Enter username")
            ci=input("Do you really want to delete your account?")
            if ci=="y":
              cur.execute("delete from accounts where username='{}'".format(user))
              con.commit()
              print("We will miss you '{}'".format(user))
    
          elif ko==4:
            receipt={}
            items=[]
            ch="y"
            cur.execute("select * from menu")
            for i in cur.fetchall():
                   items.append(i)
            while ch=="y":
              print(items)
              a=input("Enter Item ID")
              b=int(input("Enter Quantity"))
              for j in items:
                if j[0]==a:
                  receipt[a]=b*j[2]
              print(receipt)
              bill=0
              for i in receipt.values():
                bill+=i
              ch=input("Do you want to continue(y/n)?")
          elif ko==5:
             bill=0
             for i,olt in receipt.items():
                bill+=olt
             print("Final Amount",bill)
          elif ko==6:
            bill=0
            items.clear()
            receipt.clear()
          elif ko==7:
            if receipt=={}:
                print("Order your items first")
            else:
                print("Your order has been placed !")
                pay=random.randint(100,300)
                print("Your order number is",pay)
                receipt.clear()
          elif ko==8:
             break
          else:
             print("Invalid Input")
          con.commit()


        

                        
    elif a==2:
        while True:
            newuser=input("Enter username for your account")
            if len(newuser)<6:
                print("Your password must contain atleast 6 characters")
                continue
            elif len(newuser)>20:
                print("Your password must not exceed the limit of 20 characters")
                continue
            break
        while True:
            newpass=input("Enter password")
            caps=sepchr=num=0
            for i in newpass:
                if i.isdigit():
                    num+=1
                elif i.isupper():
                    caps+=1
                elif not i.isalpha():
                    sepchr+=1
                        
            if newpass.isspace():
                print("Enter password without space")
                continue
            elif caps<1 or sepchr<1 or num<1:
                print("Password must contain atleast one uppercase character , number and a special character ")
                continue
            elif len(newpass)<6:
                print("Your password must contain atleast 6 characters")
                continue
            elif len(newpass)>20:
                print("Your password must not exceed the limit of 20 characters")
                continue
            
            break
         
        while True:
            email=input("Enter email ID")
            if email[-4:]!=".com":
                print("Invalid Email")
                continue
            break
        
        cur.execute("insert into accounts values('{}','{}','{}')".format(newuser,newpass,email))
        con.commit()
        print("Account created successfully")
        print("Login Successful")
        
        user=newuser
        password=newpass
        print('Welcome to our hotel',user)
        status="Customer"
        
    if a==3:
        while True:
           id=int(input("Enter Employee ID"))
           code=input("Enter employee code")
           check=checkemp(id,code)
           if check==None:
               print("No such employee exists")
               continue
           else:
               print("Login successful")
               print("Welcome",check[2])
               status=check[3]
               print("Status:",status)
               break
           
        print()


        while status=="admin":
            l=int(input('''Choose an option:
                1)Add employee
                2)Remove employee
                3)Update staff information
                4)Display staff info
                5)Check info of an employee
                6)Display menu
                7)Change menu
                8)Quit'''))
                
            if l==1:
                while True:
                   v=int(input("Enter employee ID"))
                   check=checkemp(v)
                   if check!=None:
                       print("Id already used")
                       continue
                   break
                o=int(input("Enter Code"))
                n=input("Enter name")
                imo=input("Enter status")
                wp=input("Enter post")
                wr=input("Enter contact")
                wm=input("Enter mail")
                
                cur.execute("insert into employee values('{}','{}','{}','{}','{}','{}','{}')".format(v,o,n,imo,wp,wr,wm))
                con.commit()
            if l==2:
                t=input("Enter employee ID")
                check=checkemp(t)
                if check==None:
                    print("No such employee")
                    continue
                print(check)
                conf=input("Do you want to erase the following employee's data (y/n)")
                if conf=="y":
                    cur.execute("delete from employee where id='{}'".format(t))
                    con.commit()
                    print("Task successful")
                else:
                    continue
                
            if l==3:
                t=int(input("""
                1)Chage post
                2)Change contact
                3)Change email"""))
                
                if t==1:
                    h=input("Enter Employee ID")
                    check=checkemp(h)
                    if check==None:
                      print("No such employee")
                      continue
                    print(check)
                    p=input("Enter new post")
                    conf=input("Confirm(y/n)")
                    if conf=="y":
                       cur.execute("update employee set post='{}' where id='{}'".format(p,h))
                       con.commit()
                       print("Success")
                    else:
                        continue
                    
                elif t==2:
                    h=input("Enter employee ID")
                    check=checkemp(h)
                    if check==None:
                      print("No such employee")
                      continue
                    print(check)
                    p=input("Enter new contact")
                    if len(p)!=9:
                        print("Contact must have 9 digits")
                        continue
                    conf=input("Confirm (y/n)")
                    if conf=="y":
                        cur.execute("update employee set contact='{}' where id='{}'".format(p,h))
                        con.commit()
                        print("Task successful")
                    else:
                        continue
                    
                elif t==3:
                    h=input("Enter employee ID")
                    check=checkemp(h)
                    if check==None:
                      print("No such employee")
                      continue
                    print(check)
                    p=input("Enter new email")
                    if '@' not in p:
                        print("Invalid email")
                        continue
                    conf=input("Confirm (y/n)")
                    if conf=="y":
                        cur.execute("update employee set mail='{}' where id='{}'".format(p,h))
                        con.commit()
                        print("Task successful")
                    else:
                        continue
                else:
                    print("Invalid input")
                    
            if l==4:
                g=int(input("""Choose an option:
                  1)All staff
                  2)All staff based on their posts
                  3)No. of staff in each post
                  4)All staff holding a certain post"""))
    
                if g==1:
                        cur.execute("select * from employee")
                        for i in cur.fetchall():
                            print(i)
                elif g==2:
                        cur.execute("select * from employee order by post")
                        for i in cur.fetchall():
                            print(i)
                elif g==3:
                        cur.execute("select post,count(*) from employee group by post")
                        for i in cur.fetchall():
                            print(i)
            
                elif g==4:
                        a=input("Enter post:")
                        cur.execute("select * from employee where post='{}'".format(a))
                        for i in cur.fetchall():
                          print(i)
            
                else:
                        print("Invalid Input")
        
        
            if l==5:
                id=input("Enter Employee ID")
                check=checkemp(id)
                if check==None:
                   print("No such employee")
                else:
                   print(check)
    
            if l==6:
                cur.execute("select * from menu")
                for i in cur.fetchall():
                   print(i)
        
            if l==7:
               g=int(input("""Choose an option:
              1)Add items
              2)Remove items
              3)Change item price
               """))
    
               if g==1:
                it1=input("Enter ID")
                it2=input("Enter Name")
                it3=int(input("Enter Price"))
                cur.execute("insert into menu values('{}','{}','{}')".format(it1,it2,it3))
                con.commit()

               elif g==2:
                 it1=input("Enter ID")
        
                 cur.execute("select * from menu")
                 for i in cur.fetchall():
                   if i[0]==it1:
                     cur.execute("delete from menu where id='{}'".format(it1))
                     con.commit()
                     break
                   else:
                      print("No such item")
            
               elif g==3:
                  it1=input("Enter ID")
                  po=input("Enter price")
        
                  cur.execute("select * from menu")
                  for i in cur.fetchall():
                    if i[0]==it1:
                      cur.execute("update menu set price='{}' where id='{}'".format(po,it1))
                      con.commit()
                      break
                  else:
                    print("No such item")
    
            if l==8:
               break

        while status=='staff':
            op=int(input("""Choose an option:
            1)Display Menu
            2)Change Menu
            3)Update Personal Info
            4)Quit"""))
    
            if op==1:
                cur.execute("select * from menu")
                for i in cur.fetchall():
                  print(i)
            
            elif op==2:
                jk=int(input("""Choose an option:
                  1)Add items
                  2)Remove items
                  3)Change item price"""))
            
                if jk==1:
                  we=input("Enter ID")
                  wi=input("Enter Name")
                  wq=int(input("Enter price"))
                  cur.execute("insert into menu values('{}','{}','{}')".format(we,wi,wq))
                  con.commit()

                elif jk==2:
                  we=input("Enter ID")
                  cur.execute("select * from menu")
                  for i in cur.fetchall():
                    if i[0]==we:
                       cur.execute("delete from menu where id='{}'".format(we))
                       con.commit()
                       break
                  else:
                    print("No such item")
            
                elif jk==3:
                  we=input("Enter ID")
                  cur.execute("select * from menu")
                  for i in cur.fetchall():
                    if i[0]==we:
                       lop=int(input("Enter price"))
                       cur.execute("update menu set price='{}' where id='{}'".format(lop,we))
                       con.commit()
                       break
                  else:
                    print("No such item")
                
    
            elif op==3:
              up=int(input("""Choose:
              1)Change contact
              2)Change email"""))
        
              if up==1:
                id=input("Enter ID")
                p=input("Enter new contact")
                if len(p)!=10:
                    print("Contact must have 10 digits")
                    continue
                cur.execute("update employee set contact='{}' where id='{}'".format(p,id))
                con.commit()
              elif up==2:
               id=input("Enter ID")
               p=input("Enter new email")
               if '@' or ".com" not in p:
                 print("Invalid email")
                 continue
               conf=input("Confirm (y/n)")
               if conf=="y":
                 cur.execute("update employee set email='{}' where id='{}'".format(p,id))
                 con.commit()
                 print("Task successful")
               else:
                 continue
            elif op==4:
                break
            else:
                print("Invalid Input")
        

    elif a==4:
        print("Welcome to Gilbert's Restaurant , one of the oldest and best restaurant in the UAE.")
        print("\nReknowned for its great dishes,entertainent and its hospitality where every customer is part of the Gilbert's Family and is served with kindness and love")
        print("\nIt has been serving its customers for decades ensuring they meet their expectations in terms of their health as well as their choices of food . We have a broad menu ranging from day to days meals , fast foods and unique & rare cuisines from all around the world ")
        print("\nWe welome you to our restaurant with warm hands . Sit back and relax as we serve you with hospitality you've never experienced before !")

    elif a==5:
        feed+=1
        comment=input("We are constantly improving so as to meet our customers demands . We would be delighted to get feedback from you based on your experience of our restaurant so that we can ponder upon your queries and ensure customer satisfaction : ")
        cur.execute("insert into feedback values('{}','{}')".format(feed,comment))
        con.commit()
    elif a==6:
        print("Shutting Down...")
        break

con.commit()
        
