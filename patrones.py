"""
Sistema de Notificaciones Empresariales - SIN PATRONES DE DISEÑO
Problema: Código difícil de mantener, extender y con mucha duplicación
"""
from abc import ABC, abstractmethod
import copy

class Notification(ABC):
    def __init__(self, priority="normal"):
        self.priority = priority
    
    @abstractmethod
    def send(self):
        pass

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

class EmailBuilder(NotificationBuilder):
    def reset(self):
        self.notification = EmailNotification(
            recipient="", subject="", body="", priority="normal"
        )

    def set_recipient(self, recipient):
        self.notification.recipient = recipient

    def set_subject(self, subject):
        self.notification.subject = subject

    def set_body(self, body):
        self.notification.body = body

    def add_attachment(self, attachment):
        self.notification.attachments.append(attachment)

    def add_cc(self, cc):
        self.notification.cc.append(cc)

    def add_bcc(self, bcc):
        self.notification.bcc.append(bcc)

class SMSNotification(Notification):
    def __init__(self, phone, message, priority="normal"):
        super().__init__(priority)
        self.type = 'sms'
        self.phone = phone
        self.message = message[:160]
        if self.priority == "high":
            self.message = f"URGENTE: {self.message[:150]}"

    def send(self):
        return {
            'type': self.type,
            'phone': self.phone,
            'message': self.message,
            'priority': self.priority
        }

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

class AndroidPushNotification(PushNotification):
    def __init__(self, user_id, title, message, priority="normal", icon='android_icon.png'):
        super().__init__(user_id, title, message, priority)
        self.icon = icon
        self.sound = 'android_default_sound.mp3'
        if self.priority == "high":
            self.sound = 'android_urgent_sound.mp3'
            self.title = f"[ANDROID URGENTE] {title}"
            
    def send(self):
        return {
            'platform': 'Android', 
            'type': self.type,
            'user_id': self.user_id,
            'title': self.title, 
            'message': self.message, 
            'priority': self.priority,
            'icon': self.icon, 
            'sound': self.sound
        }

class IOSPushNotification(PushNotification):
    def __init__(self, user_id, title, message, priority="normal", badge=1):
        super().__init__(user_id, title, message, priority)
        self.badge = badge 
        self.sound = 'ios_default_sound.caf'
        if self.priority == "high":
            self.sound = 'ios_urgent_sound.caf'
            self.title = f"[IPHONE URGENTE] {title}"

    def send(self):
        return {
            'platform': 'iOS',
            'type': self.type,
            'user_id': self.user_id,
            'title': self.title,
            'message': self.message, 
            'priority': self.priority,
            'badge': self.badge, 
            'sound': self.sound
        }

class PushNotificationFactory(ABC):
    @abstractmethod
    def create_push_notification(self, **kwargs) -> PushNotification:
        pass

class AndroidPushFactory(PushNotificationFactory):
    def create_push_notification(self, **kwargs) -> PushNotification:
        return AndroidPushNotification(**kwargs)

class IOSPushFactory(PushNotificationFactory):
    def create_push_notification(self, **kwargs) -> PushNotification:
        return IOSPushNotification(**kwargs)

class NotificationCreator(ABC):
    @abstractmethod
    def create_notification(self, **kwargs):
        pass

    def send_notification(self, **kwargs):
        notification = self.create_notification(**kwargs)
        return notification.send()

class EmailCreator(NotificationCreator):
    def create_notification(self, **kwargs) -> Notification:
        return EmailNotification(**kwargs)

class SMSCreator(NotificationCreator):
    def create_notification(self, **kwargs) -> Notification:
        return SMSNotification(**kwargs)

def client_code(creator: NotificationCreator, **kwargs):
    return creator.send_notification(**kwargs)

class NotificationDirector:
    def __init__(self, builder: NotificationBuilder):
        self.builder = builder

    def construct_welcome_email(self, recipient, name):
        self.builder.reset()
        self.builder.set_recipient(recipient)
        self.builder.set_subject("¡Bienvenido a nuestra plataforma!")
        body = f"""
        Hola {name},

        ¡Bienvenido a nuestra plataforma!
        Estamos emocionados de tenerte con nosotros.

        Para comenzar, te recomendamos:
        1. Completa tu perfil
        2. Explora nuestras funcionalidades
        3. Únete a nuestra comunidad

        Saludos,
        Equipo de Onboarding
        """
        self.builder.set_body(body)
        self.builder.add_attachment("welcome_guide.pdf")
        self.builder.add_bcc("onboarding@empresa.com")
        return self.builder.get_result()

    def construct_marketing_email(self, recipient, name):
        self.builder.reset()
        self.builder.set_recipient(recipient)
        self.builder.set_subject("🎉 ¡Oferta Especial para ti!")
        body = f"""
        Hola {name},

        Tenemos una oferta exclusiva solo para ti.
        Aprovecha un 50% de descuento en todos nuestros productos.

        ¡No dejes pasar esta oportunidad!

        Saludos,
        Equipo de Marketing
        """
        self.builder.set_body(body)
        self.builder.add_attachment("offer_banner.jpg")
        self.builder.add_bcc("marketing@empresa.com")
        return self.builder.get_result()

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
#++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

def send_notification(self, notification):
        """Enviar notificación"""
        print(f"\n{'='*50}")
        print(f"Enviando notificación tipo: {notification['type']}")
        
        if notification['type'] == 'email':
            print(f"Para: {notification.recipient}")
            print(f"Asunto: {notification.subject}")
            print(f"Cuerpo: {notification.body[:100]}...")
            if notification['attachments']:
                print(f"Adjuntos: {notification.attachments}")
        
        elif notification['type'] == 'sms':
            print(f"Teléfono: {notification.p}")
            print(f"Mensaje: {notification['message']}")
        
        elif notification['type'] == 'push':
            print(f"Usuario: {notification['user_id']}")
            print(f"Título: {notification['title']}")
            print(f"Mensaje: {notification['message']}")
        
        print(f"Prioridad: {notification['priority']}")
        print(f"{'='*50}\n")

def send_notification(notification):
    """Enviar notificación (igual que el original)"""
    print(f"\n{'='*50}")
    print(f"Enviando notificación tipo: {notification.type}")
    
    if notification.type == 'email':
        print(f"Para: {notification.recipient}")
        print(f"Asunto: {notification.subject}")
        print(f"Cuerpo: {notification.body[:100]}...")
        if notification.attachments:
            print(f"Adjuntos: {notification.attachments}")
    
    elif notification.type == 'sms':
        print(f"Teléfono: {notification.phone}")
        print(f"Mensaje: {notification.message}")
    
    elif notification.type == 'push':
        print(f"Usuario: {notification.user_id}")
        print(f"Título: {notification.title}")
        print(f"Mensaje: {notification.message}")
    
    print(f"Prioridad: {notification.priority}")
    print(f"{'='*50}\n")


def main():
    print("CREANDO NOTIFICACIONES CON PATRONES DE DISEÑO\n")
    email_creator = EmailCreator()
    email = email_creator.create_notification(
        recipient="usuario@ejemplo.com",
        subject="Reunión importante",
        body="Recordatorio de reunión mañana a las 10am",
        priority="high"
    )
    send_notification(email)

    sms_creator = SMSCreator()
    sms = sms_creator.create_notification(
        phone="+52123456789",
        message="Tu código de verificación es: 123456",
        priority="high"
    )
    send_notification(sms)

    android_factory = AndroidPushFactory()
    push = android_factory.create_push_notification(
        user_id="user_123",
        title="Nueva actualización",
        message="Hay nuevas características disponibles",
        priority="normal"
    )
    send_notification(push)

    builder = EmailBuilder()
    director = NotificationDirector(builder)
    complex_email = builder.notification = EmailNotification(
        recipient="cliente@ejemplo.com",
        subject="Reporte Mensual",
        body="""Estimado cliente,

Adjunto encontrará el reporte mensual de actividades.

Quedamos atentos a cualquier duda.""",
        priority="normal"
    )
    complex_email.attachments.append("reporte_mensual.pdf")
    send_notification(complex_email)

    marketing_builder = EmailBuilder()
    marketing_director = NotificationDirector(marketing_builder)
    base_marketing_email = marketing_director.construct_marketing_email("base@ejemplo.com", "Cliente")
    
    registro = RegistroPrototipos()
    registro.registrar_prototipo("marketing_base", base_marketing_email)

    recipients = [
        {'email': 'cliente1@ejemplo.com', 'name': 'Juan'},
        {'email': 'cliente2@ejemplo.com', 'name': 'María'}
    ]
    
    for r in recipients:
        clone_email = registro.obtener_prototipo("marketing_base")
        clone_email.recipient = r['email']
        clone_email.body = clone_email.body.replace("Cliente", r['name'])
        send_notification(clone_email)

    welcome_email = director.construct_welcome_email("nuevo@ejemplo.com", "Carlos")
    registro.registrar_prototipo("welcome", welcome_email)
    welcome_clone = registro.obtener_prototipo("welcome")
    send_notification(welcome_clone)

if __name__ == "__main__":
    main()