# Patrones de diseño  
Esta tarea tiene como objetivo aprender a implementar 4 de los principales patrones de diseño creacionales los cuales veremos los siguientes:

- Factory
- Abstract factory
- Build
- Prototype

En la siguiente seccion se explicara porque se uso cada patron y en que punto del codigo original podemos encontrar esta refactorizacion.

## Factory

Como vemos en el codigo original tenemos tres tipos de notificaciones lo cual es un firme candidato para usar el patron de Factory.

```bash
def create_sms_notification(self, phone, message, priority="normal"):
# Implementacion de la funcion
```

```bash
def create_push_notification(self, user_id, title, message, priority="normal"):
# Implementacion de la funcion
```

```bash
create_email_notification(self, recipient, subject, body, priority="normal"):
# Implementacion de la funcion
```

La cual podemos abstraer en una super clase:
```bash
class Notification(ABC):
    def __init__(self, priority="normal"):
        self.priority = priority
    
    @abstractmethod
    def send(self):
        pass
```
para luego hacer las clase concreta de cada una
```bash
class EmailNotification(Notification):
# ---------------------------------------
class SMSNotification(Notification):
# ---------------------------------------
class PushNotification(Notification):
# ---------------------------------------
```

La justificacion para hacer este patron es que tenemos una notificacion pero va por distintos medios: email, sms y push por lo que podemos hacer una fabrica de cada una ya que son objetos relacionados.

## Abstract Factory

Bueno este como tal no tiene un pedazo de codigo donde podamos sacar una instruccion implicita sin embargo si nos vamos a los comentarios tenemos en especifico al problema numero 4 que nos dice:

- No hay manera elegante de crear variantes (iOS vs Android push, etc.)

Creo que esto nos inidica que queremos tener una familia de objetos relacionados como en nuestro ejemplo de familia windows, linux y mac pero ahora seria con Android y IOS y como ya tenemos implementado un metodo factory podemos extenderlo para que tambien tenga un Abstract Factory pero solo a las notificaciones de estilo push.

```bash
class PushNotification(Notification):
    def __init__(self, user_id, title, message, priority="normal"):
        super().__init__(priority)
        self.type = 'push'
        self.user_id = user_id
        self.title = title
        self.message = message

    @abstractmethod
    def send(self):
        pass
```
Tenemos nuestra notificacion tipo push donde tenemos ciertos atributos que podemos inicializar en el constructor y el metodo de mandar que implementaremos luego

y esta la heredamos a las Push Notification concretas:

```bash
class AndroidPushNotification(PushNotification):
#----------------------------------------------
class IOSPushNotification(PushNotification):
```

## Build
Utilizamos este patron en los emails ya que este metodo se recomienda utilizar cuando una clase tiene mas de 4 atributos y como podemos ver originalmente tiene bastantes:

```bash
notification = {
            'type': 'email',
            'recipient': recipient,
            'subject': subject,
            'body': body,
            'priority': priority,
            'attachments': [],
            'cc': [],
            'bcc': []
        }
# Tiene todos estos atributos si fuera un objeto por lo que podemos obtar por armarlos por partes
```

Por lo que podemos optar por hacer un Builder a nivel de notificacion en caso de que necesitemos mas builders futuros de un objeto que no sea email.

 ```bash
 class NotificationBuilder(ABC):
    def __init__(self):
        self.notification = None

    @abstractmethod
    def reset(self):
        pass

    @abstractmethod
    def set_recipient(self, recipient):
        pass

    @abstractmethod
    def set_subject(self, subject):
        pass

    @abstractmethod
    def set_body(self, body):
        pass

    def set_priority(self, priority):
        self.notification.priority = priority

    def get_result(self):
        return self.notification
 ```

 y luego podemos hacer el builder concreto:

```bash
class EmailBuilder(NotificationBuilder):
```
 Y pues basicamente cuando queremos armar un tipo de correo como los de la campaña de marketing o los de bienvenida y podemos tambien orquestarlos en el director

 ## Prototype

 Este patron se utiliza cuando vamos a usar muchos objetos del mismo tipo y queremos tener varios pero sin gastar tantos recursos entonces clonamos los objetos de un arquetipo ya establecido para esto debemos crear un metodo clone en el objeto a utilizar que este caso elegi el email ya que las campañas de marketing o los correos de bienvenida ocupan muchos correos que se traduce en muchos objetos asi que implemente el metodo clone en el EmailNotificaction:

 ```bash
 class EmailNotification(Notification):
    def __init__(self, recipient, subject, body, priority="normal"):
        super().__init__(priority)
        self.type = 'email'
        self.recipient = recipient
        self.subject = subject
        self.body = body
        self.attachments = []
        self.cc = []
        self.bcc = []
        if self.priority == "high":
            self.subject = f"[URGENTE] {self.subject}"

    def send(self):
        return {
            'type': self.type,
            'recipient': self.recipient,
            'subject': self.subject,
            'body': self.body,
            'priority': self.priority,
            'attachments': self.attachments,
            'cc': self.cc,
            'bcc': self.bcc
        }
    
    def clone(self):
        return copy.deepcopy(self)
```

y con esto retornamos una copia del objeto, pero podemos complementar con un metodo Registry para guardar los correos mas usados osea los de bienvenida y los de marketing:

```bash
class RegistroPrototipos:
    def __init__(self):
        self._prototipos = {}
    
    def registrar_prototipo(self, clave, prototipo):
        """Guarda un prototipo con una clave"""
        self._prototipos[clave] = prototipo
    
    def obtener_prototipo(self, clave):
        """Obtiene una COPIA del prototipo"""
        prototipo = self._prototipos.get(clave)
        if prototipo:
            return prototipo.clone()
        return None
```