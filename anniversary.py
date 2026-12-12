from datetime import date

def months_between(start, end):
 return (end.year-start.year)*12+end.month-start.month-(end.day<start.day)
def relationship_info(start_text):
 start=date.fromisoformat(start_text); today=date.today(); days=(today-start).days
 months=months_between(start,today)
 next_months=months+1
 y=start.year+(start.month-1+next_months)//12; m=(start.month-1+next_months)%12+1
 next_date=date(y,m,min(start.day,28))
 return start,days,months,next_date
def anniversary_message(months):
 if months==1:
  return 'Риточка, сегодня наш первый месяц. ❤️ Это только начало нашей общей истории, и мне очень хочется бережно хранить каждый момент, который мы создаём вместе. Спасибо за твоё внимание, заботу, разговоры и за то, что ты появилась в моей жизни. Я счастлив, что мы начали этот путь. Пусть впереди будет много месяцев, тёплых воспоминаний, искренности и поводов улыбаться. Я тебя люблю. ❤️'
 return f'Рита, сегодня ещё одна наша маленькая дата: {months} {"месяц" if months%10==1 and months%100!=11 else "месяца" if months%10 in (2,3,4) and months%100 not in (12,13,14) else "месяцев"} вместе. ❤️ Спасибо за твою заботу, внимание и за все моменты, которые делают нашу историю особенной. Я рад, что мы продолжаем узнавать друг друга и создавать общие воспоминания. Мне хорошо с тобой, и я надеюсь, что впереди нас ждёт ещё много добрых дней. Люблю тебя, Риточка. ❤️'

