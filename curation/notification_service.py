"""
Sistema de notificaciones para alertar cuando se encuentra una mejor imagen
"""
import os
import json
import time
from datetime import datetime
try:
    from plyer import notification
    HAS_PLYER = True
except ImportError:
    HAS_PLYER = False
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class NotificationService:
    """Servicio para enviar notificaciones del sistema"""
    
    def __init__(self, notifications_file="notifications_log.json"):
        self.notifications_file = notifications_file
        self.notifications_history = self._load_history()
    
    def _load_history(self):
        """Carga el historial de notificaciones"""
        if os.path.exists(self.notifications_file):
            try:
                with open(self.notifications_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _save_history(self):
        """Guarda el historial de notificaciones"""
        with open(self.notifications_file, 'w', encoding='utf-8') as f:
            json.dump(self.notifications_history, f, indent=2, ensure_ascii=False)
    
    def send_notification(self, title, message, notification_type="info"):
        """
        Envía una notificación del sistema
        
        Args:
            title: Título de la notificación
            message: Mensaje de la notificación
            notification_type: Tipo de notificación (info, success, warning, error)
        """
        try:
            # Enviar notificación del sistema si plyer está disponible
            if HAS_PLYER:
                notification.notify(
                    title=title,
                    message=message,
                    app_name="Image Curator",
                    timeout=10
                )
            
            # Registrar en el log
            logger.info(f"[{notification_type.upper()}] {title}: {message}")
            
            # Guardar en historial
            self.notifications_history.append({
                "timestamp": datetime.now().isoformat(),
                "type": notification_type,
                "title": title,
                "message": message
            })
            self._save_history()
            
            return True
        except Exception as e:
            logger.error(f"Error sending notification: {e}")
            return False
    
    def notify_better_image_found(self, sku, old_score, new_score, product_description):
        """
        Notifica cuando se encuentra una imagen mejor
        
        Args:
            sku: SKU del producto
            old_score: Puntaje de la imagen anterior
            new_score: Puntaje de la nueva imagen
            product_description: Descripción del producto
        """
        improvement = new_score - old_score
        
        title = f"✨ Mejor imagen encontrada - SKU {sku}"
        message = (
            f"{product_description[:50]}...\n"
            f"Mejora: {old_score:.1f} → {new_score:.1f} (+{improvement:.1f} puntos)"
        )
        
        self.send_notification(title, message, "success")
    
    def notify_image_rejected(self, sku, reason, product_description):
        """
        Notifica cuando una imagen es rechazada
        
        Args:
            sku: SKU del producto
            reason: Razón del rechazo
            product_description: Descripción del producto
        """
        title = f"❌ Imagen rechazada - SKU {sku}"
        message = f"{product_description[:50]}...\nRazón: {reason}"
        
        self.send_notification(title, message, "warning")
    
    def notify_excellent_match(self, sku, score, product_description):
        """
        Notifica cuando se encuentra un match excelente (>85%)
        
        Args:
            sku: SKU del producto
            score: Puntaje de calidad
            product_description: Descripción del producto
        """
        title = f"🎯 Match Excelente - SKU {sku}"
        message = (
            f"{product_description[:50]}...\n"
            f"Calidad: {score:.1f}/100 - ¡Producto óptimo encontrado!"
        )
        
        self.send_notification(title, message, "success")
    
    def notify_retry_attempt(self, sku, attempt, max_attempts, product_description):
        """
        Notifica cuando se intenta buscar una mejor imagen
        
        Args:
            sku: SKU del producto
            attempt: Número de intento actual
            max_attempts: Número máximo de intentos
            product_description: Descripción del producto
        """
        title = f"🔄 Buscando mejor imagen - SKU {sku}"
        message = (
            f"{product_description[:50]}...\n"
            f"Intento {attempt}/{max_attempts}"
        )
        
        self.send_notification(title, message, "info")
    
    def notify_processing_complete(self, total_processed, excellent_count, ok_count, rejected_count):
        """
        Notifica cuando se completa un ciclo de procesamiento
        
        Args:
            total_processed: Total de imágenes procesadas
            excellent_count: Cantidad de imágenes excelentes
            ok_count: Cantidad de imágenes OK
            rejected_count: Cantidad de imágenes rechazadas
        """
        title = "✅ Procesamiento completado"
        message = (
            f"Total: {total_processed} imágenes\n"
            f"Excelentes: {excellent_count} | OK: {ok_count} | Rechazadas: {rejected_count}"
        )
        
        self.send_notification(title, message, "info")
    
    def notify_all_processing_complete(self, total_products, excellent_count, ok_count, warning_count, rejected_count):
        """
        Notifica cuando TODO el procesamiento ha sido completado
        
        Args:
            total_products: Total de productos en el catálogo
            excellent_count: Cantidad de imágenes excelentes
            ok_count: Cantidad de imágenes OK
            warning_count: Cantidad de imágenes con advertencias
            rejected_count: Cantidad de imágenes rechazadas
        """
        title = "🎉 ¡CURATION COMPLETA!"
        message = (
            f"Todos los {total_products} productos han sido procesados\\n"
            f"✅ Excelentes: {excellent_count}\\n"
            f"👍 OK: {ok_count}\\n"
            f"⚠️  Advertencias: {warning_count}\\n"
            f"❌ Rechazadas: {rejected_count}\\n\\n"
            f"Puedes revisar los resultados en el dashboard HTML."
        )
        
        self.send_notification(title, message, "success")
    
    def get_recent_notifications(self, limit=10):
        """
        Obtiene las notificaciones más recientes
        
        Args:
            limit: Número máximo de notificaciones a retornar
        
        Returns:
            Lista de notificaciones recientes
        """
        return self.notifications_history[-limit:]
    
    def clear_history(self):
        """Limpia el historial de notificaciones"""
        self.notifications_history = []
        self._save_history()


# Instancia global del servicio de notificaciones
notification_service = NotificationService()
