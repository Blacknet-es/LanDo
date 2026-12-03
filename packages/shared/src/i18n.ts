export type AppLanguage = 'en' | 'es';

const translations = {
  en: {
    greeting: 'Your space, at your pace.',
    quick_checkin: 'QUICK CHECK-IN',
    how_feeling: 'How are you feeling today?',
    energy_low: 'Low',
    energy_medium: 'Medium',
    energy_high: 'High',
    cognitive_light: 'Light',
    cognitive_moderate: 'Moderate',
    cognitive_saturated: 'Overloaded',
    cognitive_load: 'Cognitive load',
    decompression_active: 'Decompression mode on',
    overwhelmed: 'A lot on your mind?',
    low_effort_tasks: 'Showing low-effort tasks',
    start_gently: 'One tap to start gently',
    flexible_plan: 'YOUR FLEXIBLE PLAN',
    one_step: 'One step at a time',
    energy_soft: 'Gentle',
    energy_fit: 'At your pace',
    energy_momentum: 'With momentum',
    tab_now: 'For now',
    tab_today: 'Today',
    tab_geofenced: 'By location',
    local_mode: 'Local mode · examples to inspire you',
    no_tasks: 'No tasks here right now.',
    empty_day: 'It is okay to leave some space in your day.',
    encouragement: 'You do not have to do it all. Just the next thing.',
    chat_placeholder: 'What is on your mind?',
    send_message: 'Send message',
    chat_hint: 'LanDo helps you find the next step.',
    logout: 'Sign out',
    change_language: 'Change language',
    priority_high: 'Important',
    priority_low: 'Flexible',
    priority_medium: 'On your list',
    location_arrival: '⌖  On arrival',
    micro_action: '✦  Micro-action',
    load_light: 'Light',
    load_moderate: 'Moderate',
    load_high: 'High',
    load_label: 'Load',
    duration_flexible: 'Flexible',
    duration_short: '≤15 min',
    time_unknown: 'Time to be confirmed',
    chat_failed: 'Could not send the message. Please try again.',
    create_account: 'Create your account',
    welcome_back: 'Good to see you',
    login_subtitle: 'A personal space to organize your day at your pace.',
    email: 'Email address',
    password: 'Password',
    create: 'Create account',
    login: 'Sign in',
    existing_account: 'I already have an account',
    new_account: 'Create a new account',
    enter_credentials: 'Enter your email and password.',
    account_exists: 'An account with that email already exists.',
    invalid_credentials: 'Incorrect email or password.',
    connection_failed: 'Could not connect to LanDo.',
    request_failed: 'LanDo could not complete that request.',
    invalid_request: 'Check the email address and password, then try again.',
    api_route_missing: 'This API route was not found. Check the API version and server deployment.',
    resource_not_found: 'The requested item could not be found.',
    service_unavailable: 'The service could not complete the request. Check that the API and database are running.',
    session_storage_failed: 'The session could not be saved on this device.',
    session_storage_read_failed: 'The saved session could not be read from this device.',
    session_storage_clear_failed: 'The session could not be cleared from this device.',
  },
  es: {
    greeting: 'Tu espacio, a tu ritmo.',
    quick_checkin: 'CHECK-IN RÁPIDO',
    how_feeling: '¿Cómo vienes hoy?',
    energy_low: 'Baja',
    energy_medium: 'Media',
    energy_high: 'Alta',
    cognitive_light: 'Ligera',
    cognitive_moderate: 'Moderada',
    cognitive_saturated: 'Saturado',
    cognitive_load: 'Carga cognitiva',
    decompression_active: 'Modo descompresión activo',
    overwhelmed: '¿Mucho en la cabeza?',
    low_effort_tasks: 'Mostrando tareas de bajo esfuerzo',
    start_gently: 'Un toque para empezar suave',
    flexible_plan: 'TU PLAN FLEXIBLE',
    one_step: 'Un paso cada vez',
    energy_soft: 'Suave',
    energy_fit: 'A tu energía',
    energy_momentum: 'Con impulso',
    tab_now: 'Para ahora',
    tab_today: 'Hoy',
    tab_geofenced: 'Por ubicación',
    local_mode: 'Modo local · ejemplos para inspirarte',
    no_tasks: 'No hay tareas por aquí.',
    empty_day: 'También está bien dejar espacio en tu día.',
    encouragement: 'No hace falta hacerlo todo. Solo lo siguiente.',
    chat_placeholder: '¿Qué tienes en mente?',
    send_message: 'Enviar mensaje',
    chat_hint: 'LanDo te ayuda a encontrar el siguiente paso.',
    logout: 'Cerrar sesión',
    change_language: 'Cambiar idioma',
    priority_high: 'Importante',
    priority_low: 'Flexible',
    priority_medium: 'En tu lista',
    location_arrival: '⌖  Al llegar',
    micro_action: '✦  Micro-acción',
    load_light: 'Ligera',
    load_moderate: 'Moderada',
    load_high: 'Alta',
    load_label: 'Carga',
    duration_flexible: 'Flexible',
    duration_short: '≤15 min',
    time_unknown: 'Hora por confirmar',
    chat_failed: 'No se pudo enviar el mensaje. Inténtalo de nuevo.',
    create_account: 'Crea tu cuenta',
    welcome_back: 'Qué bueno verte',
    login_subtitle: 'Un espacio personal para organizarte a tu ritmo.',
    email: 'Correo electrónico',
    password: 'Contraseña',
    create: 'Crear cuenta',
    login: 'Iniciar sesión',
    existing_account: 'Ya tengo una cuenta',
    new_account: 'Crear una cuenta nueva',
    enter_credentials: 'Introduce tu correo y contraseña.',
    account_exists: 'Ya existe una cuenta con ese correo.',
    invalid_credentials: 'Correo o contraseña incorrectos.',
    connection_failed: 'No se pudo conectar con LanDo.',
    request_failed: 'LanDo no pudo completar la solicitud.',
    invalid_request: 'Revisa el correo y la contraseña e inténtalo de nuevo.',
    api_route_missing: 'No se encontró esta ruta de la API. Comprueba la versión de la API y el servicio.',
    resource_not_found: 'No se encontró el elemento solicitado.',
    service_unavailable: 'El servicio no pudo completar la solicitud. Comprueba que la API y la base de datos estén activas.',
    session_storage_failed: 'No se pudo guardar la sesión en este dispositivo.',
    session_storage_read_failed: 'No se pudo leer la sesión guardada en este dispositivo.',
    session_storage_clear_failed: 'No se pudo borrar la sesión de este dispositivo.',
  },
} as const;

export type TranslationKey = keyof (typeof translations)['en'];

const statusMessageKeys: Partial<Record<number, TranslationKey>> = {
  401: 'invalid_credentials',
  409: 'account_exists',
  422: 'invalid_request',
};

export function getDeviceLanguage(): AppLanguage {
  const locale = Intl.DateTimeFormat().resolvedOptions().locale.toLowerCase();
  return locale.startsWith('en') ? 'en' : 'es';
}

export function translate(language: AppLanguage, key: TranslationKey): string {
  return translations[language][key];
}

export function translateError(
  error: unknown,
  language: AppLanguage,
  fallbackKey: TranslationKey,
): string {
  if (error && typeof error === 'object' && 'status' in error) {
    const status = error.status;
    if (typeof status === 'number') {
      if (status === 404) {
        const kind =
          'kind' in error && typeof error.kind === 'string' ? error.kind : undefined;
        if (kind === 'api_route_missing') return translate(language, 'api_route_missing');
        if (kind === 'resource_not_found') return translate(language, 'resource_not_found');
        return translate(language, 'request_failed');
      }
      const key =
        statusMessageKeys[status] ??
        (status >= 500 ? 'service_unavailable' : 'request_failed');
      return translate(language, key);
    }
  }
  return translate(language, fallbackKey);
}
