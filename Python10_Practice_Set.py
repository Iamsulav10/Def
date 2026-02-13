class programer:
    company = "microsofrt"

    def __init__(self,name,salary,pin):
        self.name = name
        self.salary = salary
        self.pin = pin

    @staticmethod
    def hello():
        print("Herro There")


p = programer("Shulav",119999 , 34532)
print(p.name,p.salary , p.pin)

r = programer("Rohan",119999 ,4329)
print(r.name,r.salary,r.pin) 
