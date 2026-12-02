// Spanish. Any key missing here falls back to English, so a translation can be added a little at a time.

import { TranslationKey } from "./en"; // the keys that exist

export const spanish: Partial<Record<TranslationKey, string>> = {
  "tabs.discover": "Descubrir",
  "tabs.events": "Eventos",
  "tabs.travel": "Viajes",
  "tabs.people": "Personas",
  "tabs.profile": "Perfil",
  "welcome.tagline": "Conoce a las personas cerca de ti a quienes les gusta lo mismo que a ti.",
  "welcome.promiseBuzz": "Recibe un aviso suave cuando alguien cerca comparte tus intereses",
  "welcome.promiseConsent": "Los nombres solo se muestran si ambos dicen que sí",
  "welcome.promiseLocation": "Nadie ve tu ubicación, solo una distancia aproximada",
  "welcome.createAccount": "Crear una cuenta",
  "welcome.haveAccount": "Ya tengo una cuenta",
  "buzz.someone": "Alguien {distance}",
  "buzz.sharesOne": "comparte 1 de tus intereses",
  "buzz.sharesMany": "comparte {count} de tus intereses",
  "buzz.byAnswers": "parece tener mucho en común contigo",
  "buzz.question": "¿Quieres saludar? Tu nombre solo se comparte si ambos dicen que sí.",
  "buzz.waiting": "¡Dijiste que sí! Esperando su respuesta (hasta 2 minutos).",
  "buzz.yes": "Sí, saludar",
  "buzz.notNow": "Ahora no",
  "buzz.gotIt": "Entendido",
  "buzz.announce": "Alguien cerca comparte tus intereses. ¿Quieres saludar?",
  "reveal.kicker": "¡HAY CONEXIÓN!",
  "reveal.title": "¡Conectaste con {name}!",
  "reveal.bothLike": "A los dos les gusta",
  "reveal.why": "Por qué podrían conectar",
  "reveal.closeBy": "Está cerca. Saluda en el chat y encuéntrense.",
  "reveal.sayHi": "Saludar",
  "reveal.later": "Más tarde",
};
