# Estructura de la Aplicación

---

## Índice
- [Introducción](#introducción)
- [Alcance del Sistema](#alcance-del-sistema)
- [Vista Administrador](#vista-administrador)
- [Vista del Coach](#vista-del-coach-coach-dashboard)
- [Vista del Atleta](#vista-del-atleta-athlete-app)
- [Flujos Funcionales](#flujos-funcionales)
- [Seguridad y Auditoría](#seguridad-y-auditoría)
- [Mapeo Funcional ↔ Base de Datos](#mapeo-funcional--base-de-datos)
- [Relación entre Vistas y Módulos](#relación-entre-vistas-y-módulos)
- [Diccionario de Datos](#diccionario-de-datos--sistema-box-crossfit)

---

## Introducción
Este documento describe la arquitectura funcional del sistema de gestión para Boxes de CrossFit.  
Su objetivo es definir los módulos operativos, las vistas de usuario y la relación entre las funcionalidades y las tablas del modelo de datos.  
El sistema está diseñado para administrar la operación completa de un box, incluyendo usuarios, clases, entrenamientos, membresías, pagos y auditoría.

---

## Alcance del Sistema

El sistema de gestión para Boxes de CrossFit está diseñado para cubrir la operación completa de un box, integrando procesos administrativos, deportivos, financieros y de seguimiento del atleta.

### Funcionalidades Incluidas
- Gestión de usuarios, roles y perfiles  
- Gestión de atletas y coaches  
- Gestión de clases y horarios  
- Reservaciones y asistencia  
- Entrenamiento y programación  
- Membresías y ciclo de vida  
- Pagos y facturación  
- Progreso del atleta  
- Notificaciones automáticas  
- Auditoría del sistema  
- Configuración del sistema  

### Funcionalidades No Incluidas
- Control de acceso físico al box  
- Procesamiento bancario directo  
- Integración con dispositivos externos  
- Gestión de inventario o productos  
- Gestión de nómina o pagos a coaches  
- Módulos de marketing o CRM  

---

## Vista Administrador

### Descripción general de la vista
La vista **Administrador** permite gestionar todos los módulos operativos del box, incluyendo usuarios, clases, membresías, facturación y configuración general del sistema.  
Es la vista con mayor nivel de permisos y acceso a todos los componentes de la plataforma.

---

### Plataforma Operativa del Box (Core Platform)

---

#### User Session (Sesión de Usuario y Autenticación)
Módulo base que controla el acceso al sistema y define la relación entre usuarios, roles y perfiles.  
Basado en las tablas **users**, **roles**, **user_profiles**, **boxes** y **box_status** del modelo de datos.

##### User Accounts (Cuentas de Usuario)
Gestión de credenciales y datos de acceso.  
Incluye:
- username  
- password  
- email  
- id_role (FK)  
- id_box (FK)  
- created_at  
- updated_at  

##### Authentication (Autenticación)
Proceso de acceso seguro al sistema.  
Incluye:
- Inicio de sesión  
- Cierre de sesión  
- Validación de credenciales  
- Recuperación de contraseña  
- Manejo de intentos fallidos  
- Bloqueo temporal  
- Validación del estado del box (Activo / Inactivo)

##### Authorization (Autorización y Roles)
Control de permisos según el rol asignado.  
Basado en la tabla **roles**, que define:
- Administrador  
- Coach  
- Atleta  

Incluye:
- Asignación de roles  
- Permisos por vista  
- Restricción de acceso a módulos  
- Integración con perfiles operativos

##### User Profiles (Perfiles de Usuario)
Relación entre la cuenta del usuario y su identidad operativa.  
Basado en la tabla **user_profiles**, que contiene:
- id_user (FK)  
- id_athlete (FK)  
- id_coach (FK)

Incluye:
- Perfil administrativo  
- Perfil de atleta  
- Perfil de coach  
- Resolución automática de la vista al iniciar sesión

##### Box Association (Asociación al Box)
Cada usuario pertenece a un box específico.  
Basado en las tablas **boxes** y **box_status**.

Incluye:
- Validación de acceso según estado del box  
- Restricción de usuarios si el box está Inactivo  
- Auditoría de accesos por box

##### Session Control (Control de Sesión)
Administración de la sesión activa del usuario.  
Incluye:
- Tokens de sesión  
- Expiración automática  
- Revocación de tokens  
- Registro de actividad  
- Integración con audit_log_json

---

#### Box Manager (Gestión del Box)
Administra la identidad y operación del box. Incluye:
- Boxes
- Usuarios
- Roles
- Perfiles de usuario

---

#### Athlete Hub (Gestión de Atletas)
Todo lo relacionado con los atletas. Incluye:
- Registro de atletas
- Perfil del atleta
- Estatus del atleta
- Tipos de sangre
- Condiciones médicas
- Evaluaciones médicas

---

#### Coach Center (Gestión de Coaches)
Todo lo relacionado con los coaches. Incluye:
- Registro de coaches
- Perfil del coach
- Estatus del coach

---

#### Class Scheduler (Clases y Horarios)
Planificación y ejecución de clases. Incluye:
- Horarios
- Capacidad por horario
- Días de la semana
- Clases generadas
- Estatus de clases

---

#### Booking & Attendance (Reservaciones y Asistencia)
Gestión de cupos y asistencia. Incluye:
- Reservaciones
- Cancelaciones
- Estatus de reservaciones
- Control de asistencia

---

#### Membership Engine (Membresías)
Control de membresías y su ciclo de vida. Incluye:
- Tipos de membresías
- Estatus de membresías
- Renovaciones
- Vencimientos

---

#### Billing System (Pagos y Facturación)
Gestión financiera del box. Incluye:
- Pagos
- Métodos de pago
- Facturas
- Estatus de facturas
- Descuentos aplicados

---

#### Training Studio (Entrenamiento y Programación)
Todo lo relacionado con el entrenamiento. Incluye:
- Ejercicios
- Categorías
- Patrones de movimiento
- WODs
- Tipos de WOD
- Ejercicios del WOD
- Warmups
- Strengths
- Skills
- Complementary
- Niveles de progresión
- Planning Control

---

#### Performance Tracker (Progreso del Atleta)
Seguimiento del rendimiento del atleta. Incluye:
- Medidas corporales
- PRs
- Historial de progreso

---

## Servicios del Sistema (Services)

---

#### Audit & Compliance (Auditoría del Sistema)
Supervisión y trazabilidad. Incluye:
- audit_log_json
- Registro de cambios
- Trazabilidad completa

---

#### Notifications (Notificaciones)
Motor de comunicación automática del sistema. Incluye:
- Notifications_config
- Notifications_log
- Scheduler de notificaciones
- Recordatorios de vencimiento
- Alertas de morosidad
- Confirmación de pagos
- Confirmación/cancelación de reservas
- Resumen de medidas
- Resumen de PRs

---

#### Discount Manager (Gestión de Descuentos)
Control de promociones y descuentos. Incluye:
- discounts
- Payment_discounts
- Reglas de aplicación
- Vigencia

---

#### Planning Engine (Motor de Planificación)
Control de carga y coherencia del entrenamiento. Incluye:
- Planning_control
- Validación de patrones
- Validación de categorías
- Control de progresión

---

## Infraestructura del Sistema (System Infrastructure)

---

#### System Catalogs (Catálogos del Sistema)
Catálogos globales. Incluye:
- Tipos de sangre
- Estatus de atletas
- Estatus de coaches
- Estatus de clases
- Estatus de reservaciones
- Estatus de membresías
- Estatus de facturas
- Categorías de ejercicios
- Patrones de movimiento
- Tipos de WOD
- Niveles de progresión

---

#### System Settings (Configuración General)
Parámetros globales del sistema. Incluye:
- Frecuencias de notificaciones  
- Activación/desactivación de servicios  
- Configuración del box  

Tablas relacionadas:
- notifications_config  
- boxes  
- box_status  

---

## VISTA DEL COACH (Coach Dashboard)

### Descripción general de la vista
La vista **Coach** permite al entrenador visualizar sus clases asignadas, registrar asistencia, consultar información de los atletas y ejecutar los entrenamientos programados.  
No tiene acceso a información financiera ni a la configuración del sistema.

---

### Coach Dashboard (Panel Principal)
- Resumen del día
- Clases asignadas
- Horarios del coach
- Asistencia en tiempo real
- Notificaciones importantes
- WOD del día

---

### My Classes (Mis Clases)
- Lista de clases del día
- Lista de clases de la semana
- Capacidad de cada clase
- Atletas inscritos
- Estado de la clase (Programada / Cancelada / Realizada)
- Control de asistencia
- Observaciones del coach

---

### Class Tools (Herramientas de Clase)
Incluye los módulos deportivos que el coach usa:
- Warmups
- Strengths
- Skills
- Complementary
- WOD asignado
- Ejercicios del WOD
- Planning Control (solo lectura)

El coach no crea WODs, pero sí los ejecuta.

---

### Athlete Insights (Atletas de la Clase)
El coach puede ver información relevante del atleta:
- Perfil básico
- Condiciones médicas
- Restricciones
- PRs
- Medidas corporales
- Historial de asistencia
- Progreso general

El coach NO ve información financiera del atleta

---

### Attendance Control (Control de Asistencia)
- Registrar asistencia
- Marcar ausencias
- Ver historial de asistencia por clase
- Ver historial de asistencia por atleta

---

### Notifications (Notificaciones del Coach)
El coach recibe:
- Confirmación de clase asignada
- Cambios de horario
- Cancelación de clase
- Notificación de atleta con restricción médica
- Notificación de atleta con PR reciente

El coach NO configura notificaciones

---

### Training Library (Biblioteca de Entrenamiento)
- Ejercicios
- Categorías
- Patrones de movimiento
- Niveles de progresión
- Tipos de WOD

---

## VISTA DEL ATLETA (Athlete App)

### Descripción general de la vista
La vista **Atleta** permite al usuario final reservar clases, consultar su progreso, registrar pagos, revisar su membresía y recibir notificaciones automáticas del sistema.  
Es la vista más orientada a la experiencia del usuario y al seguimiento del rendimiento personal.

---

### Athlete Home (Inicio del Atleta)
- Próxima clase reservada
- WOD del día
- Progreso general
- Notificaciones importantes
- Estado de membresía

---

### Class Booking (Reservar Clase)
- Calendario de clases
- Horarios disponibles
- Capacidad disponible
- Reservar cupo
- Cancelar cupo
- Historial de reservas

---

### My Membership (Mi Membresía)
- Tipo de membresía
- Fecha de inicio
- Fecha de vencimiento
- Estado (Activo / Moroso / Inactivo)
- Historial de pagos
- Facturas
- Descuentos aplicados

---

### Payments (Pagos)
- Registrar pago
- Subir comprobante
- Ver facturas
- Ver descuentos aplicados

---

### My Performance (Mi Progreso)
- PRs  
  - PRs por ejercicio  
  - Historial de PRs  
  - Comparación de progreso  
- Medidas corporales  
  - Peso  
  - Grasa  
  - Masa muscular  
  - Perímetros  
  - Historial de mediciones

---

### My Health (Mi Salud)
- Condiciones médicas
- Restricciones
- Evaluaciones médicas
- Recomendaciones del coach

---

### Notifications (Notificaciones del Atleta)
El atleta recibe:
- Confirmación de reserva
- Cancelación de reserva
- Vencimiento de membresía (3 días antes)
- Morosidad (5 días sin pago)
- Confirmación de pago
- Resumen de medidas corporales
- Resumen de PRs

El atleta NO configura notificaciones

---

### My Profile (Mi Perfil)
- Datos personales
- Foto
- Teléfono
- Email
- Actualización de datos

---

## Flujos Funcionales

### Flujo de Reservación de Clase
1. El atleta accede a **Class Booking**.  
2. Selecciona un horario disponible.  
3. Se crea un registro en la tabla `reservations`.  
4. Se actualiza la capacidad en `schedules`.  
5. Se genera una notificación en `notifications_log`.  
6. El coach visualiza la asistencia en tiempo real.

### Flujo de Pago y Facturación
1. El atleta registra un pago en **Payments**.  
2. Se crea el registro en `payments` y se genera una factura en `invoices`.  
3. Si aplica un descuento, se registra en `payment_discounts`.  
4. Se actualiza el estado de membresía en `memberships`.  
5. Se envía confirmación al atleta mediante `notifications_log`.

### Flujo de Creación de Clase
1. El administrador programa una clase en **Class Scheduler**.  
2. Se genera el registro en `classes` y se asocia al horario (`schedules`).  
3. El coach recibe la asignación mediante notificación.  
4. Los atletas pueden reservar cupos desde su vista.  
5. La asistencia se registra en `attendance`.

---

## Seguridad y Auditoría

El sistema implementa trazabilidad completa mediante la tabla `audit_log_json`, que registra:
- Tabla afectada  
- Tipo de acción (INSERT, UPDATE, DELETE)  
- Usuario responsable  
- Fecha y hora  
- Valores anteriores y nuevos (JSON)  

Además:
- Cada acción crítica (pagos, membresías, reservas, clases) genera un registro de auditoría.  
- Los accesos se validan según el estado del box (`box_status`).  
- Los tokens de sesión se revocan automáticamente al cierre o inactividad prolongada.  
- La configuración global (`System Settings`) controla la frecuencia de notificaciones y la activación de servicios.

---

# MAPEO FUNCIONAL ↔ BASE DE DATOS

## 1. Plataforma Operativa del Box (Core Platform)

### 1.1 User Session (Sesión de Usuario y Autenticación)
Tablas relacionadas:
- users  
- roles  
- user_profiles  
- boxes  
- box_status  

### 1.2 Box Manager (Gestión del Box)
Tablas relacionadas:
- boxes  
- box_status  
- users  
- roles  
- user_profiles  

### 1.3 Athlete Hub (Gestión de Atletas)
Tablas relacionadas:
- athletes  
- blood  
- status_athletes  
- medical_conditions  
- catalog_conditions  
- medical_risks  
- medical_restrictions  
- medical_evaluations  

### 1.4 Coach Center (Gestión de Coaches)
Tablas relacionadas:
- coaches  
- status_coaches  
- blood  
- boxes  

### 1.5 Class Scheduler (Clases y Horarios)
Tablas relacionadas:
- schedules  
- weekdays  
- coaches  
- classes  
- status_classes  

### 1.6 Booking & Attendance (Reservaciones y Asistencia)
Tablas relacionadas:
- reservations  
- status_reservations  
- attendance  
- classes  
- athletes  

### 1.7 Membership Engine (Membresías)
Tablas relacionadas:
- memberships  
- type_memberships  
- status_memberships  
- athletes  

### 1.8 Billing System (Pagos y Facturación)
Tablas relacionadas:
- payments  
- payments_method  
- invoices  
- status_invoices  
- discounts  
- payment_discounts  

### 1.9 Training Studio (Entrenamiento y Programación)
Tablas relacionadas:
- exercises  
- category_exercises  
- movement_pattern  
- warmups  
- strengths  
- skills  
- progression_levels  
- wods  
- wod_types  
- wod_exercises  
- complementary  
- planning_control  

### 1.10 Performance Tracker (Progreso del Atleta)
Tablas relacionadas:
- body_measurements  
- personal_records  

---

## 2. Servicios del Sistema (Services)

### 2.1 Audit & Compliance (Auditoría del Sistema)
Tablas relacionadas:
- audit_log_json  

### 2.2 Notifications (Notificaciones)
Tablas relacionadas:
- notifications_config  
- notifications_log  

### 2.3 Discount Manager (Gestión de Descuentos)
Tablas relacionadas:
- discounts  
- payment_discounts  

### 2.4 Planning Engine (Motor de Planificación)
Tablas relacionadas:
- planning_control  
- movement_pattern  
- category_exercises  
- exercises  

---

## 3. Infraestructura del Sistema (System Infrastructure)

### 3.1 System Catalogs (Catálogos del Sistema)
Tablas relacionadas:
- blood  
- status_athletes  
- status_coaches  
- status_classes  
- status_reservations  
- status_memberships  
- status_invoices  
- category_exercises  
- movement_pattern  
- wod_types  
- progression_levels  

### 3.2 System Settings (Configuración General)
Tablas relacionadas:
- notifications_config  
- boxes  
- box_status  

---

## Relación entre Vistas y Módulos

### Vista Administrador
Acceso **total** a todos los módulos del sistema:
- User Session  
- Box Manager  
- Athlete Hub  
- Coach Center  
- Class Scheduler  
- Booking & Attendance  
- Membership Engine  
- Billing System  
- Training Studio  
- Performance Tracker  
- Audit & Compliance  
- Notifications  
- Discount Manager  
- Planning Engine  
- System Catalogs  
- System Settings  

---

### Vista Coach
Acceso **parcial** y **controlado**:
- User Session — Total  
- Class Scheduler — Solo lectura  
- My Classes — Lectura y operación  
- Attendance Control — Edición  
- Class Tools — Ejecución  
- Training Studio — Solo lectura  
- Athlete Insights — Solo lectura  
- Performance Tracker — Solo lectura  
- Notifications — Lectura  
- System Catalogs — Solo lectura  

El coach **NO** accede a:
- Billing System  
- Membership Engine  
- System Settings  
- Discount Manager  
- Auditoría  
- Configuración del box  
- Información financiera del atleta  

---

### Vista Atleta
Acceso **limitado**:
- User Session — Total  
- Athlete Home — Lectura  
- Class Booking — Edición  
- My Membership — Lectura  
- Payments — Edición  
- My Performance — Lectura


# Sistema de archivo
box_crossfit/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── extensions.py
│   │   └── security.py
│   │
│   ├── models/
│   │   ├── roles.py
│   │   ├── boxes.py
│   │   ├── box_status.py
│   │
│   │   ├── users.py
│   │   ├── user_profiles.py
│   │
│   │   ├── blood.py
│   │   ├── status_athletes.py
│   │   ├── catalog_conditions.py
│   │   ├── medical_conditions.py
│   │   ├── medical_risks.py
│   │   ├── medical_restrictions.py
│   │   ├── medical_evaluations.py
│   │
│   │   ├── athletes.py
│   │   ├── status_coaches.py
│   │   ├── coaches.py
│   │
│   │   ├── weekdays.py
│   │   ├── status_classes.py
│   │   ├── classes.py
│   │   ├── schedules.py
│   │
│   │   ├── status_reservations.py
│   │   ├── reservations.py
│   │   ├── attendance.py
│   │
│   │   ├── type_memberships.py
│   │   ├── status_memberships.py
│   │   ├── memberships.py
│   │
│   │   ├── payment_methods.py
│   │   ├── status_payments.py
│   │
│   │   ├── payments.py
│   │
│   │   ├── status_invoices.py
│   │   ├── invoices.py

│   │   ├── discounts.py
│   │   ├── payment_discounts.py
│   │
│   │   ├── exercise_categories.py
│   │   ├── exercise_types.py
│   │   ├── movement_pattern.py
│   │   ├── progression_levels.py
│   │   ├── wod_types.py
│   │
│   │   ├── exercises.py
│   │   ├── warmups.py
│   │   ├── strengths.py
│   │   ├── skills.py
│   │   ├── complementary.py
│   │
│   │   ├── wods.py
│   │   ├── wod_exercises.py
│   │   ├── warmup_exercises.py
│   │   ├── strength_exercises.py
│   │   ├── skill_exercises.py
│   │   ├── complementary_exercises.py
│   │
│   │   ├── block_types.py
│   │   ├── status_planning.py
│   │
│   │   ├── planning_control.py
│   │
│   │   ├── body_measurements.py
│   │
│   │   ├── pr_types.py
│   │
│   │   ├── personal_records.py
│   │
│   │   ├── injuries.py
│   │
│   │   ├── athlete_notes.py
│   │
│   │   ├── type_notifications.py
│   │   ├── status_notifications.py
│   │
│   │   ├── notifications_config.py
│   │
│   │   ├── notifications_log.py
│   │
│   │   ├── audit_log.py
│   │
│   │   └── __init__.py
│   │
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── user_service.py
│   │   ├── athlete_service.py
│   │   ├── coach_service.py
│   │   ├── class_service.py
│   │   ├── reservation_service.py
│   │   ├── attendance_service.py
│   │   ├── membership_service.py
│   │   ├── payment_service.py
│   │   ├── invoice_service.py
│   │   ├── discount_service.py
│   │   ├── training_service.py
│   │   ├── wod_service.py
│   │   ├── planning_service.py
│   │   ├── performance_service.py
│   │   ├── notification_service.py
│   │   ├── audit_service.py
│   │   └── __init__.py
│   │
│   ├── blueprints/
│   │   ├── admin/
│   │   │   ├── routes.py
│   │   │   ├── forms.py
│   │   │   └── __init__.py
│   │   ├── coach/
│   │   │   ├── routes.py
│   │   │   ├── forms.py
│   │   │   └── __init__.py
│   │   ├── athlete/
│   │   │   ├── routes.py
│   │   │   ├── forms.py
│   │   │   └── __init__.py
│   │   ├── api/
│   │   │   ├── users_api.py
│   │   │   ├── athletes_api.py
│   │   │   ├── coaches_api.py
│   │   │   ├── classes_api.py
│   │   │   ├── reservations_api.py
│   │   │   ├── payments_api.py
│   │   │   ├── notifications_api.py
│   │   │   └── __init__.py
│   │   └── __init__.py
│   │
│   ├── utils/
│   │   ├── validators.py
│   │   ├── decorators.py
│   │   ├── helpers.py
│   │   ├── hashing.py
│   │   └── __init__.py
│   │
│   └── tests/
│       ├── test_auth.py
│       ├── test_classes.py
│       ├── test_payments.py
│       ├── test_notifications.py
│       └── __init__.py
│
├── frontend/
│   ├── templates/
│   │   ├── admin/
│   │   │   ├── dashboard.html
│   │   │   ├── users.html
│   │   │   ├── athletes.html
│   │   │   ├── coaches.html
│   │   │   ├── classes.html
│   │   │   ├── payments.html
│   │   │   ├── memberships.html
│   │   │   ├── wods.html
│   │   │   ├── notifications.html
│   │   │   └── settings.html
│   │   ├── coach/
│   │   │   ├── dashboard.html
│   │   │   ├── my_classes.html
│   │   │   ├── attendance.html
│   │   │   ├── athlete_insights.html
│   │   │   └── wod_tools.html
│   │   ├── athlete/
│   │   │   ├── home.html
│   │   │   ├── booking.html
│   │   │   ├── membership.html
│   │   │   ├── payments.html
│   │   │   ├── performance.html
│   │   │   ├── health.html
│   │   │   └── profile.html
│   │   ├── components/
│   │   │   ├── navbar.html
│   │   │   ├── sidebar.html
│   │   │   ├── modal.html
│   │   │   └── table.html
│   │   └── base.html
│   │
│   ├── static/
│   │   ├── css/
│   │   │   ├── main.css
│   │   │   ├── admin.css
│   │   │   ├── coach.css
│   │   │   └── athlete.css
│   │   ├── js/
│   │   │   ├── main.js
│   │   │   ├── admin.js
│   │   │   ├── coach.js
│   │   │   ├── athlete.js
│   │   │   ├── charts.js
│   │   │   └── api.js
│   │   ├── img/
│   │   └── vendor/
│   │       ├── bootstrap/
│   │       ├── chartjs/
│   │       └── sweetalert/
│   │
│   └── assets/
│       ├── icons/
│       └── logos/
│
├── instance/
│   └── box.db
│
├── run.py
├── requirements.txt
└── README.md
