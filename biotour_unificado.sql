-- =====================================================================
-- BioTour · base de datos unificada (Portal, Reservas y pago de planes)
-- MariaDB 10.11 · utf8mb4 · datos de demostración ficticios
--
-- 1. En phpMyAdmin, crear la base "biotour" con cotejamiento utf8mb4_unicode_ci.
-- 2. Entrar a esa base, pestaña Importar, y elegir este archivo.
-- 3. Las cuentas vienen SIN contraseña. Para asignarles la DEMO_PASSWORD de tu .env:
--      python manage.py cargar_datos_demo --solo-claves
-- =====================================================================

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
DROP TABLE IF EXISTS `actividad`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `actividad` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(80) NOT NULL,
  `activo` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `actividad` WRITE;
/*!40000 ALTER TABLE `actividad` DISABLE KEYS */;
INSERT INTO `actividad` VALUES
(1,'Trekking',1),
(2,'Pesca',1),
(3,'Kayak',1),
(4,'Avistamiento de aves',1),
(5,'Termas',1),
(6,'Cabalgata',1),
(7,'Canopy',1),
(8,'Fogata',1),
(9,'Gastronomía local',1),
(10,'Río y playa',1);
/*!40000 ALTER TABLE `actividad` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `adicional_modalidad`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `adicional_modalidad` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `servicioadicional_id` bigint(20) NOT NULL,
  `modalidad_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `adicional_modalidad_servicioadicional_id_mod_50337315_uniq` (`servicioadicional_id`,`modalidad_id`),
  KEY `adicional_modalidad_modalidad_id_f13178e0_fk_modalidad_id` (`modalidad_id`),
  CONSTRAINT `adicional_modalidad_modalidad_id_f13178e0_fk_modalidad_id` FOREIGN KEY (`modalidad_id`) REFERENCES `modalidad` (`id`),
  CONSTRAINT `adicional_modalidad_servicioadicional_id_2ce07f2b_fk_servicio_` FOREIGN KEY (`servicioadicional_id`) REFERENCES `servicio_adicional` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `adicional_modalidad` WRITE;
/*!40000 ALTER TABLE `adicional_modalidad` DISABLE KEYS */;
INSERT INTO `adicional_modalidad` VALUES
(1,1,1),
(2,1,2),
(3,1,3),
(4,1,4),
(5,2,1),
(6,2,2),
(7,2,3),
(8,2,4),
(9,3,6),
(10,3,7);
/*!40000 ALTER TABLE `adicional_modalidad` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=173 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES
(1,'Can add log entry',1,'add_logentry'),
(2,'Can change log entry',1,'change_logentry'),
(3,'Can delete log entry',1,'delete_logentry'),
(4,'Can view log entry',1,'view_logentry'),
(5,'Can add permission',2,'add_permission'),
(6,'Can change permission',2,'change_permission'),
(7,'Can delete permission',2,'delete_permission'),
(8,'Can view permission',2,'view_permission'),
(9,'Can add group',3,'add_group'),
(10,'Can change group',3,'change_group'),
(11,'Can delete group',3,'delete_group'),
(12,'Can view group',3,'view_group'),
(13,'Can add content type',4,'add_contenttype'),
(14,'Can change content type',4,'change_contenttype'),
(15,'Can delete content type',4,'delete_contenttype'),
(16,'Can view content type',4,'view_contenttype'),
(17,'Can add session',5,'add_session'),
(18,'Can change session',5,'change_session'),
(19,'Can delete session',5,'delete_session'),
(20,'Can view session',5,'view_session'),
(21,'Can add Blacklisted Token',6,'add_blacklistedtoken'),
(22,'Can change Blacklisted Token',6,'change_blacklistedtoken'),
(23,'Can delete Blacklisted Token',6,'delete_blacklistedtoken'),
(24,'Can view Blacklisted Token',6,'view_blacklistedtoken'),
(25,'Can add Outstanding Token',7,'add_outstandingtoken'),
(26,'Can change Outstanding Token',7,'change_outstandingtoken'),
(27,'Can delete Outstanding Token',7,'delete_outstandingtoken'),
(28,'Can view Outstanding Token',7,'view_outstandingtoken'),
(29,'Can add usuario',8,'add_usuario'),
(30,'Can change usuario',8,'change_usuario'),
(31,'Can delete usuario',8,'delete_usuario'),
(32,'Can view usuario',8,'view_usuario'),
(33,'Can add categoría',9,'add_categoria'),
(34,'Can change categoría',9,'change_categoria'),
(35,'Can delete categoría',9,'delete_categoria'),
(36,'Can view categoría',9,'view_categoria'),
(37,'Can add comuna',10,'add_comuna'),
(38,'Can change comuna',10,'change_comuna'),
(39,'Can delete comuna',10,'delete_comuna'),
(40,'Can view comuna',10,'view_comuna'),
(41,'Can add interés',11,'add_interes'),
(42,'Can change interés',11,'change_interes'),
(43,'Can delete interés',11,'delete_interes'),
(44,'Can view interés',11,'view_interes'),
(45,'Can add política de cancelación',12,'add_politicacancelacion'),
(46,'Can change política de cancelación',12,'change_politicacancelacion'),
(47,'Can delete política de cancelación',12,'delete_politicacancelacion'),
(48,'Can view política de cancelación',12,'view_politicacancelacion'),
(49,'Can add tramo de cancelación',13,'add_tramocancelacion'),
(50,'Can change tramo de cancelación',13,'change_tramocancelacion'),
(51,'Can delete tramo de cancelación',13,'delete_tramocancelacion'),
(52,'Can view tramo de cancelación',13,'view_tramocancelacion'),
(53,'Can add enlace de corrección',14,'add_enlacecorreccion'),
(54,'Can change enlace de corrección',14,'change_enlacecorreccion'),
(55,'Can delete enlace de corrección',14,'delete_enlacecorreccion'),
(56,'Can view enlace de corrección',14,'view_enlacecorreccion'),
(57,'Can add plan',15,'add_plan'),
(58,'Can change plan',15,'change_plan'),
(59,'Can delete plan',15,'delete_plan'),
(60,'Can view plan',15,'view_plan'),
(61,'Can add solicitud de afiliación',16,'add_solicitudafiliacion'),
(62,'Can change solicitud de afiliación',16,'change_solicitudafiliacion'),
(63,'Can delete solicitud de afiliación',16,'delete_solicitudafiliacion'),
(64,'Can view solicitud de afiliación',16,'view_solicitudafiliacion'),
(65,'Can add emprendimiento',17,'add_emprendimiento'),
(66,'Can change emprendimiento',17,'change_emprendimiento'),
(67,'Can delete emprendimiento',17,'delete_emprendimiento'),
(68,'Can view emprendimiento',17,'view_emprendimiento'),
(69,'Can add emprendimiento formal',18,'add_emprendimientoformal'),
(70,'Can change emprendimiento formal',18,'change_emprendimientoformal'),
(71,'Can delete emprendimiento formal',18,'delete_emprendimientoformal'),
(72,'Can view emprendimiento formal',18,'view_emprendimientoformal'),
(73,'Can add emprendimiento informal',19,'add_emprendimientoinformal'),
(74,'Can change emprendimiento informal',19,'change_emprendimientoinformal'),
(75,'Can delete emprendimiento informal',19,'delete_emprendimientoinformal'),
(76,'Can view emprendimiento informal',19,'view_emprendimientoinformal'),
(77,'Can add foto o video',20,'add_mediaemprendimiento'),
(78,'Can change foto o video',20,'change_mediaemprendimiento'),
(79,'Can delete foto o video',20,'delete_mediaemprendimiento'),
(80,'Can view foto o video',20,'view_mediaemprendimiento'),
(81,'Can add emprendimiento interes',21,'add_emprendimientointeres'),
(82,'Can change emprendimiento interes',21,'change_emprendimientointeres'),
(83,'Can delete emprendimiento interes',21,'delete_emprendimientointeres'),
(84,'Can view emprendimiento interes',21,'view_emprendimientointeres'),
(85,'Can add documento de formalización',22,'add_documentoformalizacion'),
(86,'Can change documento de formalización',22,'change_documentoformalizacion'),
(87,'Can delete documento de formalización',22,'delete_documentoformalizacion'),
(88,'Can view documento de formalización',22,'view_documentoformalizacion'),
(89,'Can add suscripción',23,'add_suscripcion'),
(90,'Can change suscripción',23,'change_suscripcion'),
(91,'Can delete suscripción',23,'delete_suscripcion'),
(92,'Can view suscripción',23,'view_suscripcion'),
(93,'Can add pago de membresía',24,'add_pagomembresia'),
(94,'Can change pago de membresía',24,'change_pagomembresia'),
(95,'Can delete pago de membresía',24,'delete_pagomembresia'),
(96,'Can view pago de membresía',24,'view_pagomembresia'),
(97,'Can add orden de pago',25,'add_ordenpago'),
(98,'Can change orden de pago',25,'change_ordenpago'),
(99,'Can delete orden de pago',25,'delete_ordenpago'),
(100,'Can view orden de pago',25,'view_ordenpago'),
(101,'Can add contenido del portal',26,'add_contenidoportal'),
(102,'Can change contenido del portal',26,'change_contenidoportal'),
(103,'Can delete contenido del portal',26,'delete_contenidoportal'),
(104,'Can view contenido del portal',26,'view_contenidoportal'),
(105,'Can add evento',27,'add_evento'),
(106,'Can change evento',27,'change_evento'),
(107,'Can delete evento',27,'delete_evento'),
(108,'Can view evento',27,'view_evento'),
(109,'Can add seguimiento de calidad',28,'add_seguimientocalidad'),
(110,'Can change seguimiento de calidad',28,'change_seguimientocalidad'),
(111,'Can delete seguimiento de calidad',28,'delete_seguimientocalidad'),
(112,'Can view seguimiento de calidad',28,'view_seguimientocalidad'),
(113,'Can add reseña',29,'add_resena'),
(114,'Can change reseña',29,'change_resena'),
(115,'Can delete reseña',29,'delete_resena'),
(116,'Can view reseña',29,'view_resena'),
(117,'Can add registro visita',30,'add_registrovisita'),
(118,'Can change registro visita',30,'change_registrovisita'),
(119,'Can delete registro visita',30,'delete_registrovisita'),
(120,'Can view registro visita',30,'view_registrovisita'),
(121,'Can add registro busqueda',31,'add_registrobusqueda'),
(122,'Can change registro busqueda',31,'change_registrobusqueda'),
(123,'Can delete registro busqueda',31,'delete_registrobusqueda'),
(124,'Can view registro busqueda',31,'view_registrobusqueda'),
(125,'Can add notificacion',32,'add_notificacion'),
(126,'Can change notificacion',32,'change_notificacion'),
(127,'Can delete notificacion',32,'delete_notificacion'),
(128,'Can view notificacion',32,'view_notificacion'),
(129,'Can add registro actividad',33,'add_registroactividad'),
(130,'Can change registro actividad',33,'change_registroactividad'),
(131,'Can delete registro actividad',33,'delete_registroactividad'),
(132,'Can view registro actividad',33,'view_registroactividad'),
(133,'Can add perfil de emprendedor',34,'add_perfilemprendedor'),
(134,'Can change perfil de emprendedor',34,'change_perfilemprendedor'),
(135,'Can delete perfil de emprendedor',34,'delete_perfilemprendedor'),
(136,'Can view perfil de emprendedor',34,'view_perfilemprendedor'),
(137,'Can add actividad',35,'add_actividad'),
(138,'Can change actividad',35,'change_actividad'),
(139,'Can delete actividad',35,'delete_actividad'),
(140,'Can view actividad',35,'view_actividad'),
(141,'Can add disponibilidad',36,'add_disponibilidad'),
(142,'Can change disponibilidad',36,'change_disponibilidad'),
(143,'Can delete disponibilidad',36,'delete_disponibilidad'),
(144,'Can view disponibilidad',36,'view_disponibilidad'),
(145,'Can add modalidad',37,'add_modalidad'),
(146,'Can change modalidad',37,'change_modalidad'),
(147,'Can delete modalidad',37,'delete_modalidad'),
(148,'Can view modalidad',37,'view_modalidad'),
(149,'Can add servicio adicional',38,'add_servicioadicional'),
(150,'Can change servicio adicional',38,'change_servicioadicional'),
(151,'Can delete servicio adicional',38,'delete_servicioadicional'),
(152,'Can view servicio adicional',38,'view_servicioadicional'),
(153,'Can add reserva',39,'add_reserva'),
(154,'Can change reserva',39,'change_reserva'),
(155,'Can delete reserva',39,'delete_reserva'),
(156,'Can view reserva',39,'view_reserva'),
(157,'Can add reserva adicional',40,'add_reservaadicional'),
(158,'Can change reserva adicional',40,'change_reservaadicional'),
(159,'Can delete reserva adicional',40,'delete_reservaadicional'),
(160,'Can view reserva adicional',40,'view_reservaadicional'),
(161,'Can add solicitud cambio',41,'add_solicitudcambio'),
(162,'Can change solicitud cambio',41,'change_solicitudcambio'),
(163,'Can delete solicitud cambio',41,'delete_solicitudcambio'),
(164,'Can view solicitud cambio',41,'view_solicitudcambio'),
(165,'Can add evaluación',42,'add_evaluacion'),
(166,'Can change evaluación',42,'change_evaluacion'),
(167,'Can delete evaluación',42,'delete_evaluacion'),
(168,'Can view evaluación',42,'view_evaluacion'),
(169,'Can add calendario ics',43,'add_calendarioics'),
(170,'Can change calendario ics',43,'change_calendarioics'),
(171,'Can delete calendario ics',43,'delete_calendarioics'),
(172,'Can view calendario ics',43,'view_calendarioics');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `calendario_ics`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `calendario_ics` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `token` varchar(64) NOT NULL,
  `creado_en` datetime(6) NOT NULL,
  `regenerado_en` datetime(6) DEFAULT NULL,
  `emprendimiento_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `token` (`token`),
  UNIQUE KEY `emprendimiento_id` (`emprendimiento_id`),
  CONSTRAINT `calendario_ics_emprendimiento_id_8482fd9f_fk_emprendim` FOREIGN KEY (`emprendimiento_id`) REFERENCES `emprendimiento` (`id_emprendimiento`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `calendario_ics` WRITE;
/*!40000 ALTER TABLE `calendario_ics` DISABLE KEYS */;
INSERT INTO `calendario_ics` VALUES
(1,'9A6BfYgMJm7q9E39EWSgo8euqrQOILFzsazCw-SIjYs','2026-12-16 19:01:03.047750',NULL,1),
(2,'vrjE9yZkkykc5DSi56ngd6i_LHDXC4AavV9_GuR9ceY','2026-12-16 19:01:03.048465',NULL,2),
(3,'QbR9t8ySnWCKmR730meCC3je-s7u-SLqoX-Q-YegZ6Q','2026-12-16 19:01:03.049340',NULL,3),
(4,'JNJQYGiGfD0oziZYnfaDCnNUA5QX2bv3wtcRouTcO4E','2026-12-16 19:01:03.050151',NULL,4),
(5,'M-Pl2Ma8c8EzRS4nW-N6dwzUIMOlVA-CUSE5zYlg2bA','2026-12-16 19:01:03.050736',NULL,5);
/*!40000 ALTER TABLE `calendario_ics` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `categoria`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `categoria` (
  `id_categoria` int(11) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(60) NOT NULL,
  `icono` varchar(40) DEFAULT NULL,
  PRIMARY KEY (`id_categoria`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `categoria` WRITE;
/*!40000 ALTER TABLE `categoria` DISABLE KEYS */;
INSERT INTO `categoria` VALUES
(1,'Hospedaje','cama'),
(2,'Gastronomía','cubiertos'),
(3,'Lugares imperdibles','montana'),
(4,'Eventos y ferias','calendario'),
(5,'Emprendimientos locales','tienda'),
(6,'Servicios turísticos','brujula');
/*!40000 ALTER TABLE `categoria` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `comuna`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `comuna` (
  `id_comuna` int(11) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(80) NOT NULL,
  `sector_principal` varchar(80) DEFAULT NULL,
  `etapa` smallint(5) unsigned NOT NULL CHECK (`etapa` >= 0),
  `activa` tinyint(1) NOT NULL,
  `codigo` varchar(25) DEFAULT NULL,
  PRIMARY KEY (`id_comuna`),
  UNIQUE KEY `nombre` (`nombre`),
  UNIQUE KEY `codigo` (`codigo`)
) ENGINE=InnoDB AUTO_INCREMENT=34 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `comuna` WRITE;
/*!40000 ALTER TABLE `comuna` DISABLE KEYS */;
INSERT INTO `comuna` VALUES
(1,'Antuco','Volcán Antuco y Laguna del Laja',1,1,'ANTUCO'),
(2,'Alto Biobío','Ralco y Lonquimay',1,1,'ALTO_BIOBIO'),
(3,'Santa Bárbara','Río Biobío',1,1,'SANTA_BARBARA'),
(4,'Los Ángeles','Salto del Laja',1,1,'LOS_ANGELES'),
(5,'Quilleco','Canteras',1,1,'QUILLECO'),
(6,'Concepción',NULL,2,0,'CONCEPCION'),
(7,'Coronel',NULL,2,0,'CORONEL'),
(8,'Chiguayante',NULL,2,0,'CHIGUAYANTE'),
(9,'Florida',NULL,2,0,'FLORIDA'),
(10,'Hualpén',NULL,2,0,'HUALPEN'),
(11,'Hualqui',NULL,2,0,'HUALQUI'),
(12,'Lota',NULL,2,0,'LOTA'),
(13,'Penco',NULL,2,0,'PENCO'),
(14,'San Pedro de la Paz',NULL,2,0,'SAN_PEDRO_DE_LA_PAZ'),
(15,'Santa Juana',NULL,2,1,'SANTA_JUANA'),
(16,'Talcahuano',NULL,2,0,'TALCAHUANO'),
(17,'Tomé',NULL,2,0,'TOME'),
(18,'Arauco',NULL,2,0,'ARAUCO'),
(19,'Cañete',NULL,2,0,'CANETE'),
(20,'Contulmo',NULL,2,0,'CONTULMO'),
(21,'Curanilahue',NULL,2,0,'CURANILAHUE'),
(22,'Lebu',NULL,2,0,'LEBU'),
(23,'Los Álamos',NULL,2,0,'LOS_ALAMOS'),
(24,'Tirúa',NULL,2,0,'TIRUA'),
(25,'Cabrero',NULL,2,0,'CABRERO'),
(26,'Laja',NULL,2,0,'LAJA'),
(27,'Mulchén',NULL,2,0,'MULCHEN'),
(28,'Nacimiento',NULL,2,0,'NACIMIENTO'),
(29,'Negrete',NULL,2,0,'NEGRETE'),
(30,'Quilaco',NULL,2,0,'QUILACO'),
(31,'San Rosendo',NULL,2,0,'SAN_ROSENDO'),
(32,'Tucapel',NULL,2,0,'TUCAPEL'),
(33,'Yumbel',NULL,2,0,'YUMBEL');
/*!40000 ALTER TABLE `comuna` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `contenido_portal`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `contenido_portal` (
  `id_contenido` int(11) NOT NULL AUTO_INCREMENT,
  `seccion` varchar(20) NOT NULL,
  `tipo` varchar(6) NOT NULL,
  `clave_objeto` varchar(255) NOT NULL,
  `titulo` varchar(120) DEFAULT NULL,
  `activo` tinyint(1) NOT NULL,
  `orden` smallint(5) unsigned NOT NULL CHECK (`orden` >= 0),
  PRIMARY KEY (`id_contenido`),
  UNIQUE KEY `clave_objeto` (`clave_objeto`),
  CONSTRAINT `chk_contenido_seccion` CHECK (`seccion` in ('PORTADA','BANNER','SECCION')),
  CONSTRAINT `chk_contenido_tipo` CHECK (`tipo` in ('FOTO','VIDEO'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `contenido_portal` WRITE;
/*!40000 ALTER TABLE `contenido_portal` DISABLE KEYS */;
/*!40000 ALTER TABLE `contenido_portal` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `disponibilidad`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `disponibilidad` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `fecha` date NOT NULL,
  `estado` varchar(10) NOT NULL,
  `origen` varchar(8) NOT NULL,
  `creado_en` datetime(6) NOT NULL,
  `reserva_id` bigint(20) DEFAULT NULL,
  `modalidad_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `disp_modalidad_fecha_uniq` (`modalidad_id`,`fecha`),
  KEY `disponibilidad_reserva_id_4bf7e503_fk_reserva_id` (`reserva_id`),
  CONSTRAINT `disponibilidad_modalidad_id_a40039c2_fk_modalidad_id` FOREIGN KEY (`modalidad_id`) REFERENCES `modalidad` (`id`),
  CONSTRAINT `disponibilidad_reserva_id_4bf7e503_fk_reserva_id` FOREIGN KEY (`reserva_id`) REFERENCES `reserva` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `disponibilidad` WRITE;
/*!40000 ALTER TABLE `disponibilidad` DISABLE KEYS */;
INSERT INTO `disponibilidad` VALUES
(1,'2027-01-15','RESERVADA','RESERVA','2026-12-16 19:01:03.057471',3,1),
(2,'2027-01-16','RESERVADA','RESERVA','2026-12-16 19:01:03.057687',3,1),
(3,'2026-12-26','RESERVADA','RESERVA','2026-12-16 19:01:03.058699',4,6),
(4,'2026-11-26','RESERVADA','RESERVA','2026-12-16 19:01:03.061419',8,2),
(5,'2026-11-27','RESERVADA','RESERVA','2026-12-16 19:01:03.061583',8,2),
(6,'2026-11-06','RESERVADA','RESERVA','2026-12-16 19:01:03.069725',9,1),
(7,'2026-10-17','RESERVADA','RESERVA','2026-12-16 19:01:03.076119',10,1),
(8,'2026-10-18','RESERVADA','RESERVA','2026-12-16 19:01:03.076311',10,1),
(9,'2026-12-08','RESERVADA','RESERVA','2026-12-16 19:01:03.082494',11,2),
(10,'2026-12-01','RESERVADA','RESERVA','2026-12-16 19:01:03.085656',12,6),
(11,'2026-11-21','RESERVADA','RESERVA','2026-12-16 19:01:03.091586',13,5),
(12,'2026-12-13','RESERVADA','RESERVA','2026-12-16 19:01:03.098172',14,2),
(13,'2026-10-07','RESERVADA','RESERVA','2026-12-16 19:01:03.419514',15,11),
(14,'2026-10-08','RESERVADA','RESERVA','2026-12-16 19:01:03.419707',15,11),
(15,'2026-10-17','RESERVADA','RESERVA','2026-12-16 19:01:03.425711',16,11),
(16,'2026-10-18','RESERVADA','RESERVA','2026-12-16 19:01:03.425887',16,11),
(17,'2026-10-27','RESERVADA','RESERVA','2026-12-16 19:01:03.431454',17,11),
(18,'2026-10-28','RESERVADA','RESERVA','2026-12-16 19:01:03.431643',17,11),
(19,'2026-11-06','RESERVADA','RESERVA','2026-12-16 19:01:03.437033',18,11),
(20,'2026-11-07','RESERVADA','RESERVA','2026-12-16 19:01:03.437194',18,11),
(21,'2026-11-16','RESERVADA','RESERVA','2026-12-16 19:01:03.442542',19,11),
(22,'2026-11-17','RESERVADA','RESERVA','2026-12-16 19:01:03.442714',19,11),
(23,'2026-11-26','RESERVADA','RESERVA','2026-12-16 19:01:03.463478',20,11),
(24,'2026-11-27','RESERVADA','RESERVA','2026-12-16 19:01:03.463733',20,11);
/*!40000 ALTER TABLE `disponibilidad` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext DEFAULT NULL,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) unsigned NOT NULL CHECK (`action_flag` >= 0),
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_usuario_id_usuario` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_usuario_id_usuario` FOREIGN KEY (`user_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=44 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES
(1,'admin','logentry'),
(14,'afiliacion','enlacecorreccion'),
(15,'afiliacion','plan'),
(16,'afiliacion','solicitudafiliacion'),
(3,'auth','group'),
(2,'auth','permission'),
(29,'calidad','resena'),
(28,'calidad','seguimientocalidad'),
(42,'calificaciones','evaluacion'),
(35,'catalogo','actividad'),
(36,'catalogo','disponibilidad'),
(37,'catalogo','modalidad'),
(38,'catalogo','servicioadicional'),
(9,'catalogos','categoria'),
(10,'catalogos','comuna'),
(11,'catalogos','interes'),
(12,'catalogos','politicacancelacion'),
(13,'catalogos','tramocancelacion'),
(32,'comun','notificacion'),
(33,'comun','registroactividad'),
(26,'contenido','contenidoportal'),
(27,'contenido','evento'),
(4,'contenttypes','contenttype'),
(8,'cuentas','usuario'),
(41,'emprendedor','solicitudcambio'),
(22,'emprendimientos','documentoformalizacion'),
(17,'emprendimientos','emprendimiento'),
(18,'emprendimientos','emprendimientoformal'),
(19,'emprendimientos','emprendimientoinformal'),
(21,'emprendimientos','emprendimientointeres'),
(20,'emprendimientos','mediaemprendimiento'),
(31,'estadisticas','registrobusqueda'),
(30,'estadisticas','registrovisita'),
(43,'integraciones','calendarioics'),
(25,'membresias','ordenpago'),
(24,'membresias','pagomembresia'),
(23,'membresias','suscripcion'),
(39,'reservas','reserva'),
(40,'reservas','reservaadicional'),
(5,'sessions','session'),
(6,'token_blacklist','blacklistedtoken'),
(7,'token_blacklist','outstandingtoken'),
(34,'usuarios','perfilemprendedor');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=61 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES
(1,'cuentas','0001_initial','2026-12-16 19:00:53.043970'),
(2,'contenttypes','0001_initial','2026-12-16 19:00:53.069899'),
(3,'admin','0001_initial','2026-12-16 19:00:53.128162'),
(4,'admin','0002_logentry_remove_auto_add','2026-12-16 19:00:53.130256'),
(5,'admin','0003_logentry_add_action_flag_choices','2026-12-16 19:00:53.132306'),
(6,'catalogos','0001_initial','2026-12-16 19:00:53.249623'),
(7,'afiliacion','0001_initial','2026-12-16 19:00:53.626558'),
(8,'afiliacion','0002_planes','2026-12-16 19:00:53.634473'),
(9,'afiliacion','0003_plan_beneficios_plan_orden','2026-12-16 19:00:53.686797'),
(10,'afiliacion','0004_beneficios_planes','2026-12-16 19:00:53.692762'),
(11,'contenttypes','0002_remove_content_type_name','2026-12-16 19:00:53.731845'),
(12,'auth','0001_initial','2026-12-16 19:00:53.862017'),
(13,'auth','0002_alter_permission_name_max_length','2026-12-16 19:00:53.888852'),
(14,'auth','0003_alter_user_email_max_length','2026-12-16 19:00:53.891532'),
(15,'auth','0004_alter_user_username_opts','2026-12-16 19:00:53.893759'),
(16,'auth','0005_alter_user_last_login_null','2026-12-16 19:00:53.895888'),
(17,'auth','0006_require_contenttypes_0002','2026-12-16 19:00:53.896236'),
(18,'auth','0007_alter_validators_add_error_messages','2026-12-16 19:00:53.898977'),
(19,'auth','0008_alter_user_username_max_length','2026-12-16 19:00:53.901677'),
(20,'auth','0009_alter_user_last_name_max_length','2026-12-16 19:00:53.907672'),
(21,'auth','0010_alter_group_name_max_length','2026-12-16 19:00:53.927359'),
(22,'auth','0011_update_proxy_permissions','2026-12-16 19:00:53.933604'),
(23,'auth','0012_alter_user_first_name_max_length','2026-12-16 19:00:53.936060'),
(24,'emprendimientos','0001_initial','2026-12-16 19:00:55.093829'),
(25,'emprendimientos','0002_reglas_formal_informal','2026-12-16 19:00:55.120682'),
(26,'calidad','0001_initial','2026-12-16 19:00:55.218316'),
(27,'calidad','0002_resenas','2026-12-16 19:00:55.371531'),
(28,'calidad','0003_alter_resena_comentario','2026-12-16 19:00:55.378792'),
(29,'catalogo','0001_initial','2026-12-16 19:00:55.433698'),
(30,'reservas','0001_initial','2026-12-16 19:00:55.829847'),
(31,'calificaciones','0001_initial','2026-12-16 19:00:55.934585'),
(32,'calificaciones','0002_initial','2026-12-16 19:00:56.114964'),
(33,'catalogo','0002_initial','2026-12-16 19:00:56.499721'),
(34,'catalogos','0002_datos_iniciales','2026-12-16 19:00:56.533162'),
(35,'catalogos','0003_comuna_codigo','2026-12-16 19:00:56.563011'),
(36,'catalogos','0004_codigos_comuna','2026-12-16 19:00:56.603741'),
(37,'comun','0001_initial','2026-12-16 19:00:56.777033'),
(38,'contenido','0001_initial','2026-12-16 19:00:56.916664'),
(39,'cuentas','0002_usuario_bloqueado_en_usuario_debe_cambiar_password_and_more','2026-12-16 19:00:57.191495'),
(40,'emprendedor','0001_initial','2026-12-16 19:00:57.354162'),
(41,'emprendimientos','0003_remove_emprendimiento_chk_emp_estado_and_more','2026-12-16 19:00:58.803672'),
(42,'estadisticas','0001_initial','2026-12-16 19:00:59.025116'),
(43,'integraciones','0001_initial','2026-12-16 19:00:59.078667'),
(44,'membresias','0001_initial','2026-12-16 19:00:59.609393'),
(45,'membresias','0002_suscripcion_cancelacion_solicitada_en_and_more','2026-12-16 19:00:59.680876'),
(46,'membresias','0003_mercado_pago_prueba','2026-12-16 19:00:59.884849'),
(47,'sessions','0001_initial','2026-12-16 19:00:59.911334'),
(48,'token_blacklist','0001_initial','2026-12-16 19:01:00.034081'),
(49,'token_blacklist','0002_outstandingtoken_jti_hex','2026-12-16 19:01:00.059093'),
(50,'token_blacklist','0003_auto_20171017_2007','2026-12-16 19:01:00.080598'),
(51,'token_blacklist','0004_auto_20171017_2013','2026-12-16 19:01:00.132627'),
(52,'token_blacklist','0005_remove_outstandingtoken_jti','2026-12-16 19:01:00.161607'),
(53,'token_blacklist','0006_auto_20171017_2113','2026-12-16 19:01:00.185764'),
(54,'token_blacklist','0007_auto_20171017_2214','2026-12-16 19:01:00.423817'),
(55,'token_blacklist','0008_migrate_to_bigautofield','2026-12-16 19:01:00.614497'),
(56,'token_blacklist','0010_fix_migrate_to_bigautofield','2026-12-16 19:01:00.640075'),
(57,'token_blacklist','0011_linearizes_history','2026-12-16 19:01:00.640902'),
(58,'token_blacklist','0012_alter_outstandingtoken_user','2026-12-16 19:01:00.661292'),
(59,'token_blacklist','0013_alter_blacklistedtoken_options_and_more','2026-12-16 19:01:00.673992'),
(60,'usuarios','0001_initial','2026-12-16 19:01:00.752507');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `documento_formalizacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `documento_formalizacion` (
  `id_documento` int(11) NOT NULL AUTO_INCREMENT,
  `tipo` varchar(20) NOT NULL,
  `clave_objeto` varchar(255) NOT NULL,
  `estado` varchar(10) NOT NULL,
  `fecha_subida` datetime(6) NOT NULL,
  `fecha_revision` datetime(6) DEFAULT NULL,
  `id_emprendimiento` int(11) NOT NULL,
  PRIMARY KEY (`id_documento`),
  UNIQUE KEY `clave_objeto` (`clave_objeto`),
  KEY `documento_formalizac_id_emprendimiento_8ace6ea8_fk_emprendim` (`id_emprendimiento`),
  CONSTRAINT `documento_formalizac_id_emprendimiento_8ace6ea8_fk_emprendim` FOREIGN KEY (`id_emprendimiento`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `chk_documento_tipo` CHECK (`tipo` in ('INICIO_ACTIVIDADES','PATENTE','SERNATUR')),
  CONSTRAINT `chk_documento_estado` CHECK (`estado` in ('PENDIENTE','APROBADO','RECHAZADO'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `documento_formalizacion` WRITE;
/*!40000 ALTER TABLE `documento_formalizacion` DISABLE KEYS */;
/*!40000 ALTER TABLE `documento_formalizacion` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `emprendimiento`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `emprendimiento` (
  `id_emprendimiento` int(11) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(150) NOT NULL,
  `descripcion` longtext NOT NULL,
  `sector` varchar(120) DEFAULT NULL,
  `latitud_aprox` decimal(8,5) DEFAULT NULL,
  `longitud_aprox` decimal(8,5) DEFAULT NULL,
  `tipo_formalizacion` varchar(10) NOT NULL,
  `estado` varchar(12) NOT NULL,
  `destacado` tinyint(1) NOT NULL,
  `es_ejemplo` tinyint(1) NOT NULL,
  `calificacion_promedio` decimal(3,2) DEFAULT NULL,
  `total_resenas` int(10) unsigned NOT NULL CHECK (`total_resenas` >= 0),
  `fecha_publicacion` datetime(6) DEFAULT NULL,
  `id_categoria` int(11) NOT NULL,
  `id_comuna` int(11) NOT NULL,
  `id_emprendedor` int(11) NOT NULL,
  `id_solicitud` int(11) NOT NULL,
  `accesibilidad_detalle` longtext NOT NULL,
  `accesible` tinyint(1) NOT NULL,
  `actualizado_en` datetime(6) NOT NULL,
  `condiciones_seguridad` longtext NOT NULL,
  `creado_en` datetime(6) NOT NULL,
  `direccion_exacta` varchar(255) NOT NULL,
  `estado_permanencia` varchar(18) NOT NULL,
  `google_place_id` varchar(255) NOT NULL,
  `hora_ingreso` time(6) NOT NULL,
  `hora_salida` time(6) NOT NULL,
  `incluye` longtext NOT NULL,
  `indicaciones_acceso` longtext NOT NULL,
  `latitud` decimal(9,6) DEFAULT NULL,
  `longitud` decimal(9,6) DEFAULT NULL,
  `no_incluye` longtext NOT NULL,
  `normas` longtext NOT NULL,
  `precio_desde` int(10) unsigned DEFAULT NULL CHECK (`precio_desde` >= 0),
  `requisitos_participacion` longtext NOT NULL,
  `restricciones` longtext NOT NULL,
  `subtipo` varchar(20) NOT NULL,
  `tipo` varchar(12) NOT NULL,
  PRIMARY KEY (`id_emprendimiento`),
  UNIQUE KEY `id_solicitud` (`id_solicitud`),
  KEY `idx_emp_estado_comuna` (`estado`,`id_comuna`),
  KEY `idx_emp_estado_categoria` (`estado`,`id_categoria`),
  KEY `idx_emp_estado_tipo` (`estado`,`tipo_formalizacion`),
  KEY `emprendimiento_id_categoria_4fc88820_fk_categoria_id_categoria` (`id_categoria`),
  KEY `emprendimiento_id_comuna_f922ebc2_fk_comuna_id_comuna` (`id_comuna`),
  KEY `emprendimiento_id_emprendedor_50935c3b_fk_usuario_id_usuario` (`id_emprendedor`),
  KEY `idx_emp_estado_calif` (`estado`,`calificacion_promedio`),
  KEY `emprendimiento_precio_desde_dcb6ec6d` (`precio_desde`),
  KEY `emprendimiento_subtipo_a90357b2` (`subtipo`),
  CONSTRAINT `emprendimiento_id_categoria_4fc88820_fk_categoria_id_categoria` FOREIGN KEY (`id_categoria`) REFERENCES `categoria` (`id_categoria`),
  CONSTRAINT `emprendimiento_id_comuna_f922ebc2_fk_comuna_id_comuna` FOREIGN KEY (`id_comuna`) REFERENCES `comuna` (`id_comuna`),
  CONSTRAINT `emprendimiento_id_emprendedor_50935c3b_fk_usuario_id_usuario` FOREIGN KEY (`id_emprendedor`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `emprendimiento_id_solicitud_51c26168_fk_solicitud` FOREIGN KEY (`id_solicitud`) REFERENCES `solicitud_afiliacion` (`id_solicitud`),
  CONSTRAINT `chk_emp_tipo` CHECK (`tipo_formalizacion` in ('FORMAL','INFORMAL')),
  CONSTRAINT `chk_emp_calificacion` CHECK (`calificacion_promedio` is null or `calificacion_promedio` >= 1 and `calificacion_promedio` <= 5),
  CONSTRAINT `chk_emp_estado` CHECK (`estado` in ('PUBLICADO','OCULTO','DADO_DE_BAJA','BORRADOR','DESACTIVADO')),
  CONSTRAINT `chk_emp_servicio` CHECK (`tipo` in ('ALOJAMIENTO','EXPERIENCIA'))
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `emprendimiento` WRITE;
/*!40000 ALTER TABLE `emprendimiento` DISABLE KEYS */;
INSERT INTO `emprendimiento` VALUES
(1,'Cabañas Bosque Nativo','Complejo de cabañas rodeado de bosque nativo, a pasos del río.','Sector Tanahuillín',NULL,NULL,'FORMAL','PUBLICADO',1,0,4.67,3,'2026-12-16 19:01:02.705956',1,15,4,1,'Cabaña 2p con rampa y baño adaptado.',1,'2026-12-16 19:01:02.709088','','2026-12-16 19:01:02.708883','Camino a Tanahuillín km 4,5','ACTIVO_DESTACADO','','15:00:00.000000','12:00:00.000000','Ropa de cama, toallas, leña para la estufa, estacionamiento.','Desde la plaza de Santa Juana, 4,5 km por camino de ripio.',-37.170000,-72.940000,'Alimentación (salvo desayuno adicional).','No se permiten fiestas. Silencio desde las 23:00.',45000,'','','CABANAS','ALOJAMIENTO'),
(2,'Canopy Valle de Antuco','Circuitos de canopy sobre el bosque con vista al volcán Antuco.','Ruta Q-45',NULL,NULL,'FORMAL','PUBLICADO',1,0,4.50,2,'2026-12-16 19:01:02.803322',6,1,5,2,'',0,'2026-12-16 19:01:02.805963','Arnés certificado, casco y guía en cada plataforma.','2026-12-16 19:01:02.805830','Ruta Q-45 km 82','ACTIVO_DESTACADO','','15:00:00.000000','12:00:00.000000','','Portón verde a la derecha.',NULL,NULL,'','',12000,'Edad mínima 8 años. Peso máximo 110 kg.','','CANOPY','EXPERIENCIA'),
(3,'Camping Ribera del Biobío','Sitios de camping a orillas del río Biobío, con baños y quinchos.','Ribera norte',NULL,NULL,'FORMAL','PUBLICADO',0,0,NULL,0,'2026-12-16 19:01:02.878416',1,3,6,3,'',0,'2026-12-16 19:01:02.880263','','2026-12-16 19:01:02.880150','Camino Santa Bárbara–Quilaco km 3','NUEVO','','15:00:00.000000','12:00:00.000000','','',NULL,NULL,'','',12000,'','','CAMPING','ALOJAMIENTO'),
(4,'Refugio Volcán Antuco','Cabañas al pie del volcán Antuco, cerca de la laguna del Laja.','Laguna del Laja',NULL,NULL,'FORMAL','PUBLICADO',0,0,2.00,5,'2026-12-16 19:01:02.959946',1,1,7,4,'',0,'2026-12-16 19:01:02.961927','','2026-12-16 19:01:02.961804','Ruta Q-45 km 90','SUSPENDIDO','','15:00:00.000000','12:00:00.000000','','',NULL,NULL,'','',70000,'','','CABANAS','ALOJAMIENTO'),
(5,'Hostal Las Araucarias','Hostal familiar con 6 habitaciones y desayuno casero, a pasos del río Biobío.','Centro',NULL,NULL,'FORMAL','PUBLICADO',0,0,NULL,0,'2026-12-16 19:01:03.031093',1,3,8,5,'',0,'2026-12-16 19:01:03.034637','','2026-12-16 19:01:03.034437','Calle Rosas 450','NUEVO','','15:00:00.000000','12:00:00.000000','','',NULL,NULL,'','',38000,'','','HOSPEDAJE','ALOJAMIENTO'),
(6,'Cabalgatas Los Robles','Cabalgatas guiadas por senderos del valle de Antuco, con vista al volcán.',NULL,NULL,NULL,'INFORMAL','PUBLICADO',0,0,NULL,0,'2026-12-16 19:01:03.532859',6,1,14,6,'',0,'2026-12-16 19:01:03.535428','','2026-12-16 19:01:03.535312','Camino al volcán km 5','NUEVO','','15:00:00.000000','12:00:00.000000','','',NULL,NULL,'','',NULL,'','','CABALGATA','EXPERIENCIA');
/*!40000 ALTER TABLE `emprendimiento` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `emprendimiento_actividad`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `emprendimiento_actividad` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `emprendimiento_id` int(11) NOT NULL,
  `actividad_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `emprendimiento_actividad_emprendimiento_id_activi_e03b8c60_uniq` (`emprendimiento_id`,`actividad_id`),
  KEY `emprendimiento_actividad_actividad_id_d6de5f56_fk_actividad_id` (`actividad_id`),
  CONSTRAINT `emprendimiento_activ_emprendimiento_id_8f40a0ba_fk_emprendim` FOREIGN KEY (`emprendimiento_id`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `emprendimiento_actividad_actividad_id_d6de5f56_fk_actividad_id` FOREIGN KEY (`actividad_id`) REFERENCES `actividad` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `emprendimiento_actividad` WRITE;
/*!40000 ALTER TABLE `emprendimiento_actividad` DISABLE KEYS */;
INSERT INTO `emprendimiento_actividad` VALUES
(2,1,1),
(1,1,8),
(3,1,10),
(4,2,1),
(5,2,7),
(7,3,2),
(8,3,3),
(6,3,10),
(9,4,1),
(11,5,2),
(10,5,9);
/*!40000 ALTER TABLE `emprendimiento_actividad` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `emprendimiento_formal`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `emprendimiento_formal` (
  `id_emprendimiento` int(11) NOT NULL,
  `tipo_persona` varchar(10) NOT NULL,
  `rut` varchar(12) NOT NULL,
  `razon_social` varchar(150) DEFAULT NULL,
  `inicio_actividades_verificado` tinyint(1) NOT NULL,
  `fecha_verificacion` datetime(6) DEFAULT NULL,
  `registro_sernatur` varchar(60) DEFAULT NULL,
  `condiciones` longtext DEFAULT NULL,
  `id_admin_verificador` int(11) DEFAULT NULL,
  `id_politica` int(11) DEFAULT NULL,
  PRIMARY KEY (`id_emprendimiento`),
  UNIQUE KEY `rut` (`rut`),
  KEY `emprendimiento_forma_id_admin_verificador_3805cac0_fk_usuario_i` (`id_admin_verificador`),
  KEY `emprendimiento_forma_id_politica_6719245a_fk_politica_` (`id_politica`),
  CONSTRAINT `emprendimiento_forma_id_admin_verificador_3805cac0_fk_usuario_i` FOREIGN KEY (`id_admin_verificador`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `emprendimiento_forma_id_emprendimiento_3e2044ae_fk_emprendim` FOREIGN KEY (`id_emprendimiento`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `emprendimiento_forma_id_politica_6719245a_fk_politica_` FOREIGN KEY (`id_politica`) REFERENCES `politica_cancelacion` (`id_politica`),
  CONSTRAINT `chk_formal_tipo_persona` CHECK (`tipo_persona` in ('NATURAL','EMPRESA'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `emprendimiento_formal` WRITE;
/*!40000 ALTER TABLE `emprendimiento_formal` DISABLE KEYS */;
INSERT INTO `emprendimiento_formal` VALUES
(1,'NATURAL','20000000-5',NULL,1,'2026-12-16 19:01:02.705956',NULL,NULL,1,2),
(2,'NATURAL','20000001-3',NULL,1,'2026-12-16 19:01:02.803322',NULL,NULL,1,1),
(3,'NATURAL','20000002-1',NULL,1,'2026-12-16 19:01:02.878416',NULL,NULL,1,3),
(4,'NATURAL','20000003-K',NULL,1,'2026-12-16 19:01:02.959946',NULL,NULL,1,2),
(5,'NATURAL','20000004-8',NULL,1,'2026-12-16 19:01:03.031093',NULL,NULL,1,1);
/*!40000 ALTER TABLE `emprendimiento_formal` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'STRICT_TRANS_TABLES' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_formal_valida_tipo BEFORE INSERT ON emprendimiento_formal
FOR EACH ROW
BEGIN
  IF (SELECT tipo_formalizacion FROM emprendimiento WHERE id_emprendimiento = NEW.id_emprendimiento) <> 'FORMAL' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El emprendimiento no esta registrado como FORMAL';
  END IF;
END 
*/;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `emprendimiento_informal`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `emprendimiento_informal` (
  `id_emprendimiento` int(11) NOT NULL,
  `whatsapp` varchar(20) NOT NULL,
  `estado_formalizacion` varchar(15) NOT NULL,
  `fecha_limite_formalizacion` date DEFAULT NULL,
  PRIMARY KEY (`id_emprendimiento`),
  CONSTRAINT `emprendimiento_infor_id_emprendimiento_95cd6d8f_fk_emprendim` FOREIGN KEY (`id_emprendimiento`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `chk_informal_estado` CHECK (`estado_formalizacion` in ('PENDIENTE','EN_TRAMITE','SOLICITA_CAMBIO'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `emprendimiento_informal` WRITE;
/*!40000 ALTER TABLE `emprendimiento_informal` DISABLE KEYS */;
INSERT INTO `emprendimiento_informal` VALUES
(6,'+56 9 8123 4567','PENDIENTE','2027-06-14');
/*!40000 ALTER TABLE `emprendimiento_informal` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'STRICT_TRANS_TABLES' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_informal_valida_tipo BEFORE INSERT ON emprendimiento_informal
FOR EACH ROW
BEGIN
  IF (SELECT tipo_formalizacion FROM emprendimiento WHERE id_emprendimiento = NEW.id_emprendimiento) <> 'INFORMAL' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El emprendimiento no esta registrado como INFORMAL';
  END IF;
END 
*/;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `emprendimiento_interes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `emprendimiento_interes` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `id_emprendimiento` int(11) NOT NULL,
  `id_interes` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_emprendimiento_interes` (`id_emprendimiento`,`id_interes`),
  KEY `emprendimiento_interes_id_interes_bcbf5bf3_fk_interes_id_interes` (`id_interes`),
  CONSTRAINT `emprendimiento_inter_id_emprendimiento_1b02b61a_fk_emprendim` FOREIGN KEY (`id_emprendimiento`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `emprendimiento_interes_id_interes_bcbf5bf3_fk_interes_id_interes` FOREIGN KEY (`id_interes`) REFERENCES `interes` (`id_interes`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `emprendimiento_interes` WRITE;
/*!40000 ALTER TABLE `emprendimiento_interes` DISABLE KEYS */;
INSERT INTO `emprendimiento_interes` VALUES
(1,1,1),
(2,1,5),
(3,2,1),
(4,2,2),
(5,3,1),
(6,3,6),
(7,4,1),
(8,4,2),
(9,5,3),
(10,5,4),
(11,6,2),
(12,6,5);
/*!40000 ALTER TABLE `emprendimiento_interes` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `enlace_correccion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `enlace_correccion` (
  `id_enlace` int(11) NOT NULL AUTO_INCREMENT,
  `token` varchar(36) NOT NULL,
  `usado` tinyint(1) NOT NULL,
  `desactivado` tinyint(1) NOT NULL,
  `fecha_creacion` datetime(6) NOT NULL,
  `fecha_uso` datetime(6) DEFAULT NULL,
  `id_solicitud` int(11) NOT NULL,
  PRIMARY KEY (`id_enlace`),
  UNIQUE KEY `token` (`token`),
  KEY `enlace_correccion_id_solicitud_82b90e39_fk_solicitud` (`id_solicitud`),
  CONSTRAINT `enlace_correccion_id_solicitud_82b90e39_fk_solicitud` FOREIGN KEY (`id_solicitud`) REFERENCES `solicitud_afiliacion` (`id_solicitud`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `enlace_correccion` WRITE;
/*!40000 ALTER TABLE `enlace_correccion` DISABLE KEYS */;
/*!40000 ALTER TABLE `enlace_correccion` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `evaluacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `evaluacion` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `calificacion_general` smallint(5) unsigned NOT NULL CHECK (`calificacion_general` >= 0),
  `atencion` smallint(5) unsigned DEFAULT NULL CHECK (`atencion` >= 0),
  `limpieza` smallint(5) unsigned DEFAULT NULL CHECK (`limpieza` >= 0),
  `cumplimiento` smallint(5) unsigned DEFAULT NULL CHECK (`cumplimiento` >= 0),
  `calidad_seguridad` smallint(5) unsigned DEFAULT NULL CHECK (`calidad_seguridad` >= 0),
  `precio_calidad` smallint(5) unsigned DEFAULT NULL CHECK (`precio_calidad` >= 0),
  `comentario` longtext NOT NULL,
  `estado_moderacion` varchar(10) NOT NULL,
  `motivo_moderacion` longtext NOT NULL,
  `moderada_en` datetime(6) DEFAULT NULL,
  `alerta_palabras` tinyint(1) NOT NULL,
  `respuesta_prestador` longtext NOT NULL,
  `respuesta_estado` varchar(10) NOT NULL,
  `respuesta_en` datetime(6) DEFAULT NULL,
  `revision_solicitada` tinyint(1) NOT NULL,
  `motivo_revision` longtext NOT NULL,
  `revision_resuelta_en` datetime(6) DEFAULT NULL,
  `creada_en` datetime(6) NOT NULL,
  `emprendimiento_id` int(11) NOT NULL,
  `moderada_por_id` int(11) DEFAULT NULL,
  `resena_id` int(11) DEFAULT NULL,
  `reserva_id` bigint(20) NOT NULL,
  `viajero_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `reserva_id` (`reserva_id`),
  UNIQUE KEY `resena_id` (`resena_id`),
  KEY `evaluacion_moderada_por_id_055b0e1f_fk_usuario_id_usuario` (`moderada_por_id`),
  KEY `evaluacion_viajero_id_db2e4fe2_fk_usuario_id_usuario` (`viajero_id`),
  KEY `eval_emp_estado_idx` (`emprendimiento_id`,`estado_moderacion`),
  KEY `eval_estado_creada_idx` (`estado_moderacion`,`creada_en`),
  CONSTRAINT `evaluacion_emprendimiento_id_6b181360_fk_emprendim` FOREIGN KEY (`emprendimiento_id`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `evaluacion_moderada_por_id_055b0e1f_fk_usuario_id_usuario` FOREIGN KEY (`moderada_por_id`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `evaluacion_resena_id_b86f715a_fk_resena_id_resena` FOREIGN KEY (`resena_id`) REFERENCES `resena` (`id_resena`),
  CONSTRAINT `evaluacion_reserva_id_ac8f6a4b_fk_reserva_id` FOREIGN KEY (`reserva_id`) REFERENCES `reserva` (`id`),
  CONSTRAINT `evaluacion_viajero_id_db2e4fe2_fk_usuario_id_usuario` FOREIGN KEY (`viajero_id`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `eval_general_1_5` CHECK (`calificacion_general` >= 1 and `calificacion_general` <= 5)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `evaluacion` WRITE;
/*!40000 ALTER TABLE `evaluacion` DISABLE KEYS */;
INSERT INTO `evaluacion` VALUES
(1,5,5,4,5,NULL,NULL,'Hermoso lugar, la tinaja fue lo mejor.','PUBLICADA','','2026-12-16 19:01:03.064846',0,'¡Gracias por visitarnos, Alex!','PUBLICADA',NULL,0,'',NULL,'2026-12-16 19:01:03.061850',1,1,1,8,2),
(2,4,4,3,4,NULL,NULL,'Muy limpio y tranquilo.','PUBLICADA','','2026-12-16 19:01:03.072169',0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.069991',1,1,2,9,3),
(3,5,5,4,5,NULL,NULL,'','PUBLICADA','','2026-12-16 19:01:03.078501',0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.076532',1,1,3,10,2),
(4,3,3,2,3,NULL,NULL,'Bien, aunque el camino estaba difícil.','PENDIENTE','',NULL,0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.082727',1,NULL,4,11,3),
(5,5,5,4,5,NULL,NULL,'Adrenalina pura y guías muy atentos.','PUBLICADA','','2026-12-16 19:01:03.087844',0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.085885',2,1,5,12,2),
(6,4,4,3,4,NULL,NULL,'Corto pero entretenido.','PUBLICADA','','2026-12-16 19:01:03.094084',0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.091932',2,1,6,13,3),
(7,5,5,4,5,NULL,NULL,'Cabaña limpia y muy buena atención. Volveremos.','PUBLICADA','','2026-12-16 19:01:03.421930',0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.419947',4,1,7,15,9),
(8,1,1,1,1,NULL,NULL,'La cabaña estaba sucia y nadie nos recibió al llegar.','PUBLICADA','','2026-12-16 19:01:03.427885',0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.426099',4,1,8,16,10),
(9,2,2,1,2,NULL,NULL,'No había agua caliente y el desayuno no era lo ofrecido.','PUBLICADA','','2026-12-16 19:01:03.433656',0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.431863',4,1,9,17,11),
(10,1,1,1,1,NULL,NULL,'Cancelaron nuestra actividad sin aviso y no respondieron.','PUBLICADA','','2026-12-16 19:01:03.439196',0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.437412',4,1,10,18,12),
(11,1,1,1,1,NULL,NULL,'Nos cobraron un servicio que no se entregó.','PUBLICADA','','2026-12-16 19:01:03.445840',0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.442918',4,1,11,19,13),
(12,3,3,2,3,NULL,NULL,'Pésimos. Escríbanme al +56 9 1234 5678 y les cuento todo.','RECHAZADA','Publica datos personales (número de teléfono)','2026-12-16 19:01:03.466104',0,'','',NULL,0,'',NULL,'2026-12-16 19:01:03.463983',4,1,12,20,9);
/*!40000 ALTER TABLE `evaluacion` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `evento`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `evento` (
  `id_evento` int(11) NOT NULL AUTO_INCREMENT,
  `titulo` varchar(120) NOT NULL,
  `descripcion` longtext DEFAULT NULL,
  `fecha_inicio` date NOT NULL,
  `fecha_fin` date DEFAULT NULL,
  `publicado` tinyint(1) NOT NULL,
  `id_comuna` int(11) NOT NULL,
  PRIMARY KEY (`id_evento`),
  KEY `evento_id_comuna_df04bbfa_fk_comuna_id_comuna` (`id_comuna`),
  CONSTRAINT `evento_id_comuna_df04bbfa_fk_comuna_id_comuna` FOREIGN KEY (`id_comuna`) REFERENCES `comuna` (`id_comuna`),
  CONSTRAINT `chk_evento_fechas` CHECK (`fecha_fin` is null or `fecha_fin` >= `fecha_inicio`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `evento` WRITE;
/*!40000 ALTER TABLE `evento` DISABLE KEYS */;
INSERT INTO `evento` VALUES
(1,'Feria costumbrista de Antuco','Comidas típicas, artesanía local y música en vivo en la plaza de Antuco.','2026-12-27','2026-12-28',1,1);
/*!40000 ALTER TABLE `evento` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `interes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `interes` (
  `id_interes` int(11) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(60) NOT NULL,
  PRIMARY KEY (`id_interes`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `interes` WRITE;
/*!40000 ALTER TABLE `interes` DISABLE KEYS */;
INSERT INTO `interes` VALUES
(2,'Aventura'),
(4,'Cultura local'),
(6,'Fotografía'),
(3,'Gastronomía'),
(1,'Naturaleza'),
(5,'Vida de campo');
/*!40000 ALTER TABLE `interes` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `media_emprendimiento`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `media_emprendimiento` (
  `id_media` int(11) NOT NULL AUTO_INCREMENT,
  `tipo` varchar(6) NOT NULL,
  `clave_objeto` varchar(255) NOT NULL,
  `orden` smallint(5) unsigned NOT NULL CHECK (`orden` >= 0),
  `es_portada` tinyint(1) NOT NULL,
  `subido_por` varchar(15) NOT NULL,
  `fecha_subida` datetime(6) NOT NULL,
  `id_emprendimiento` int(11) NOT NULL,
  `modalidad_id` bigint(20) DEFAULT NULL,
  `texto_alternativo` varchar(200) NOT NULL,
  PRIMARY KEY (`id_media`),
  UNIQUE KEY `clave_objeto` (`clave_objeto`),
  KEY `media_emprendimiento_id_emprendimiento_96035e6d_fk_emprendim` (`id_emprendimiento`),
  KEY `media_emprendimiento_modalidad_id_4e5b10ab_fk_modalidad_id` (`modalidad_id`),
  CONSTRAINT `media_emprendimiento_id_emprendimiento_96035e6d_fk_emprendim` FOREIGN KEY (`id_emprendimiento`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `media_emprendimiento_modalidad_id_4e5b10ab_fk_modalidad_id` FOREIGN KEY (`modalidad_id`) REFERENCES `modalidad` (`id`),
  CONSTRAINT `chk_media_tipo` CHECK (`tipo` in ('FOTO','VIDEO'))
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `media_emprendimiento` WRITE;
/*!40000 ALTER TABLE `media_emprendimiento` DISABLE KEYS */;
INSERT INTO `media_emprendimiento` VALUES
(1,'FOTO','emprendimientos/2026/12/474b06f2128346c68a7cedb76cdb2062.jpg',0,1,'EMPRENDEDOR','2026-12-16 19:01:02.721897',1,NULL,'Bosque nativo y río junto a las cabañas'),
(2,'FOTO','emprendimientos/2026/12/0ebb2fd0c7d24c0dba5da3796a5865b6.jpg',1,0,'EMPRENDEDOR','2026-12-16 19:01:02.724950',1,NULL,'Poza natural a pasos del complejo'),
(3,'FOTO','emprendimientos/2026/12/12ea6a7e68d74c27b684ff9fd6e8f45b.jpg',2,0,'EMPRENDEDOR','2026-12-16 19:01:02.727102',1,1,'Entorno de la cabaña 2 personas'),
(4,'FOTO','emprendimientos/2026/12/600731d378de4b77ae0f468514e02ffa.jpg',3,0,'EMPRENDEDOR','2026-12-16 19:01:02.731549',1,2,'Entorno de la cabaña 4 personas'),
(5,'FOTO','emprendimientos/2026/12/e144e3c2900f4a5ba6e2357622ebfa18.jpg',4,0,'EMPRENDEDOR','2026-12-16 19:01:02.733505',1,3,'Entorno de la cabaña 6 personas'),
(6,'FOTO','emprendimientos/2026/12/645dd8a5b4f142f88bae1bc7cf1c3354.jpg',5,0,'EMPRENDEDOR','2026-12-16 19:01:02.735632',1,4,'Entorno de la cabaña 8 personas'),
(7,'FOTO','emprendimientos/2026/12/b30e3afdaee347ab869acbcb0c1ee03d.jpg',0,1,'EMPRENDEDOR','2026-12-16 19:01:02.812365',2,NULL,'Cascadas del valle de Antuco'),
(8,'FOTO','emprendimientos/2026/12/c34ead43e2b54f5cb070b76912def78c.jpg',1,0,'EMPRENDEDOR','2026-12-16 19:01:02.814532',2,NULL,'Mirador sobre el bosque del circuito'),
(9,'FOTO','emprendimientos/2026/12/aab0d92cabe64201bbd0debdc7b6af9c.jpg',0,1,'EMPRENDEDOR','2026-12-16 19:01:02.886439',3,NULL,'Atardecer a orillas del río'),
(10,'FOTO','emprendimientos/2026/12/5f07ab8babc84e46931005a2359713fd.jpg',1,0,'EMPRENDEDOR','2026-12-16 19:01:02.888325',3,NULL,'Ribera con sombra de bosque nativo'),
(11,'FOTO','emprendimientos/2026/12/1d36e2ca252f4627a21af04c465b75c9.jpg',0,1,'EMPRENDEDOR','2026-12-16 19:01:02.964661',4,NULL,'Laguna del Laja y sierra nevada'),
(12,'FOTO','emprendimientos/2026/12/ed4186a6699749a6ba528c8b104e1a97.jpg',0,1,'EMPRENDEDOR','2026-12-16 19:01:03.039716',5,NULL,'Río Biobío cerca del hostal'),
(13,'FOTO','emprendimientos/2026/12/6a2c6f27faeb4f3285ed1ad51be1a06c.jpg',0,1,'EMPRENDEDOR','2026-12-16 19:01:03.536355',6,NULL,'Sendero con vista a las cascadas');
/*!40000 ALTER TABLE `media_emprendimiento` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `modalidad`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `modalidad` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(120) NOT NULL,
  `descripcion` longtext NOT NULL,
  `caracteristicas` longtext NOT NULL,
  `precio` int(10) unsigned NOT NULL CHECK (`precio` >= 0),
  `tipo_precio` varchar(18) NOT NULL,
  `capacidad_minima` smallint(5) unsigned NOT NULL CHECK (`capacidad_minima` >= 0),
  `capacidad_maxima` smallint(5) unsigned NOT NULL CHECK (`capacidad_maxima` >= 0),
  `duracion_minutos` int(10) unsigned DEFAULT NULL CHECK (`duracion_minutos` >= 0),
  `hora_inicio` time(6) DEFAULT NULL,
  `activo` tinyint(1) NOT NULL,
  `orden` smallint(5) unsigned NOT NULL CHECK (`orden` >= 0),
  `creado_en` datetime(6) NOT NULL,
  `actualizado_en` datetime(6) NOT NULL,
  `emprendimiento_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `modalidad_precio_9c1c0df9` (`precio`),
  KEY `mod_emp_activo_idx` (`emprendimiento_id`,`activo`),
  CONSTRAINT `modalidad_emprendimiento_id_b0bb2e97_fk_emprendim` FOREIGN KEY (`emprendimiento_id`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `mod_precio_positivo` CHECK (`precio` > 0),
  CONSTRAINT `mod_capacidad_valida` CHECK (`capacidad_minima` <= `capacidad_maxima`)
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `modalidad` WRITE;
/*!40000 ALTER TABLE `modalidad` DISABLE KEYS */;
INSERT INTO `modalidad` VALUES
(1,'Cabaña 2 personas','Cabaña equipada para 2 personas con cocina y terraza.','',45000,'POR_NOCHE',1,2,NULL,NULL,1,0,'2026-12-16 19:01:02.713006','2026-12-16 19:01:02.713019',1),
(2,'Cabaña 4 personas','Cabaña equipada para 4 personas con cocina y terraza.','',65000,'POR_NOCHE',1,4,NULL,NULL,1,1,'2026-12-16 19:01:02.714824','2026-12-16 19:01:02.714838',1),
(3,'Cabaña 6 personas','Cabaña equipada para 6 personas con cocina y terraza.','',85000,'POR_NOCHE',1,6,NULL,NULL,1,2,'2026-12-16 19:01:02.716296','2026-12-16 19:01:02.716310',1),
(4,'Cabaña 8 personas','Cabaña equipada para 8 personas con cocina y terraza.','',110000,'POR_NOCHE',1,8,NULL,NULL,1,3,'2026-12-16 19:01:02.717585','2026-12-16 19:01:02.717597',1),
(5,'Circuito 200 m','Recorrido de 200 metros con 4 plataformas.','',12000,'POR_PERSONA',1,10,30,'10:00:00.000000',1,0,'2026-12-16 19:01:02.808431','2026-12-16 19:01:02.808443',2),
(6,'Circuito 300 m','Recorrido de 300 metros con 6 plataformas.','',18000,'POR_PERSONA',1,10,45,'10:00:00.000000',1,1,'2026-12-16 19:01:02.809584','2026-12-16 19:01:02.809592',2),
(7,'Circuito 500 m','Recorrido de 500 metros con 10 plataformas.','',25000,'POR_PERSONA',1,10,75,'10:00:00.000000',1,2,'2026-12-16 19:01:02.810539','2026-12-16 19:01:02.810547',2),
(8,'Sitio de camping N°1','Sitio para carpa con mesa y punto de luz.','',12000,'POR_PERSONA_NOCHE',1,6,NULL,NULL,1,1,'2026-12-16 19:01:02.882398','2026-12-16 19:01:02.882418',3),
(9,'Sitio de camping N°2','Sitio para carpa con mesa y punto de luz.','',12000,'POR_PERSONA_NOCHE',1,6,NULL,NULL,1,2,'2026-12-16 19:01:02.884264','2026-12-16 19:01:02.884278',3),
(10,'Sitio de camping N°3','Sitio para carpa con mesa y punto de luz.','',12000,'POR_PERSONA_NOCHE',1,6,NULL,NULL,1,3,'2026-12-16 19:01:02.885585','2026-12-16 19:01:02.885595',3),
(11,'Cabaña familiar','Cabaña para 5 personas.','',70000,'POR_NOCHE',1,5,NULL,NULL,1,0,'2026-12-16 19:01:02.963696','2026-12-16 19:01:02.963708',4),
(12,'Habitación doble','Incluye desayuno casero.','',38000,'POR_NOCHE',1,2,NULL,NULL,1,0,'2026-12-16 19:01:03.037675','2026-12-16 19:01:03.037689',5),
(13,'Habitación familiar','Incluye desayuno casero.','',62000,'POR_NOCHE',1,4,NULL,NULL,1,1,'2026-12-16 19:01:03.038868','2026-12-16 19:01:03.038879',5);
/*!40000 ALTER TABLE `modalidad` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `notificacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `notificacion` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `destinatario_rol` varchar(15) NOT NULL,
  `tipo` varchar(40) NOT NULL,
  `titulo` varchar(150) NOT NULL,
  `mensaje` longtext NOT NULL,
  `enlace` varchar(255) NOT NULL,
  `datos` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`datos`)),
  `leida` tinyint(1) NOT NULL,
  `creado_en` datetime(6) NOT NULL,
  `destinatario_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `notif_usuario_idx` (`destinatario_id`,`leida`,`creado_en` DESC),
  KEY `notif_rol_idx` (`destinatario_rol`,`leida`,`creado_en` DESC),
  CONSTRAINT `notificacion_destinatario_id_20ab7bfa_fk_usuario_id_usuario` FOREIGN KEY (`destinatario_id`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `notif_con_destinatario` CHECK (`destinatario_id` is not null or `destinatario_rol` <> '')
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `notificacion` WRITE;
/*!40000 ALTER TABLE `notificacion` DISABLE KEYS */;
INSERT INTO `notificacion` VALUES
(1,'','evaluacion_publicada','Tu reseña fue publicada','Cabañas Bosque Nativo','/mis-resenas','{}',0,'2026-12-16 19:01:03.067985',2),
(2,'','evaluacion_publicada','Tienes una nueva reseña','Cabañas Bosque Nativo: 5 de 5.','/emprendedor/evaluaciones','{}',0,'2026-12-16 19:01:03.068428',4),
(3,'','evaluacion_publicada','Tu reseña fue publicada','Cabañas Bosque Nativo','/mis-resenas','{}',0,'2026-12-16 19:01:03.074600',3),
(4,'','evaluacion_publicada','Tienes una nueva reseña','Cabañas Bosque Nativo: 4 de 5.','/emprendedor/evaluaciones','{}',0,'2026-12-16 19:01:03.074920',4),
(5,'','evaluacion_publicada','Tu reseña fue publicada','Cabañas Bosque Nativo','/mis-resenas','{}',0,'2026-12-16 19:01:03.081009',2),
(6,'','evaluacion_publicada','Tienes una nueva reseña','Cabañas Bosque Nativo: 5 de 5.','/emprendedor/evaluaciones','{}',0,'2026-12-16 19:01:03.081334',4),
(7,'','evaluacion_publicada','Tu reseña fue publicada','Canopy Valle de Antuco','/mis-resenas','{}',0,'2026-12-16 19:01:03.090261',2),
(8,'','evaluacion_publicada','Tienes una nueva reseña','Canopy Valle de Antuco: 5 de 5.','/emprendedor/evaluaciones','{}',0,'2026-12-16 19:01:03.090573',5),
(9,'','evaluacion_publicada','Tu reseña fue publicada','Canopy Valle de Antuco','/mis-resenas','{}',0,'2026-12-16 19:01:03.096559',3),
(10,'','evaluacion_publicada','Tienes una nueva reseña','Canopy Valle de Antuco: 4 de 5.','/emprendedor/evaluaciones','{}',0,'2026-12-16 19:01:03.096894',5),
(11,'','evaluacion_publicada','Tu reseña fue publicada','Refugio Volcán Antuco','/mis-resenas','{}',0,'2026-12-16 19:01:03.424214',9),
(12,'','evaluacion_publicada','Tienes una nueva reseña','Refugio Volcán Antuco: 5 de 5.','/emprendedor/evaluaciones','{}',0,'2026-12-16 19:01:03.424512',7),
(13,'','evaluacion_publicada','Tu reseña fue publicada','Refugio Volcán Antuco','/mis-resenas','{}',0,'2026-12-16 19:01:03.430115',10),
(14,'','evaluacion_publicada','Tienes una nueva reseña','Refugio Volcán Antuco: 1 de 5.','/emprendedor/evaluaciones','{}',0,'2026-12-16 19:01:03.430423',7),
(15,'','evaluacion_publicada','Tu reseña fue publicada','Refugio Volcán Antuco','/mis-resenas','{}',0,'2026-12-16 19:01:03.435757',11),
(16,'','evaluacion_publicada','Tienes una nueva reseña','Refugio Volcán Antuco: 2 de 5.','/emprendedor/evaluaciones','{}',0,'2026-12-16 19:01:03.436057',7),
(17,'','evaluacion_publicada','Tu reseña fue publicada','Refugio Volcán Antuco','/mis-resenas','{}',0,'2026-12-16 19:01:03.441294',12),
(18,'','evaluacion_publicada','Tienes una nueva reseña','Refugio Volcán Antuco: 1 de 5.','/emprendedor/evaluaciones','{}',0,'2026-12-16 19:01:03.441589',7),
(19,'','evaluacion_publicada','Tu reseña fue publicada','Refugio Volcán Antuco','/mis-resenas','{}',0,'2026-12-16 19:01:03.461774',13),
(20,'','evaluacion_publicada','Tienes una nueva reseña','Refugio Volcán Antuco: 1 de 5.','/emprendedor/evaluaciones','{}',0,'2026-12-16 19:01:03.462164',7),
(21,'','evaluacion_rechazada','Tu reseña no fue publicada','Refugio Volcán Antuco: Publica datos personales (número de teléfono)','/mis-resenas','{}',0,'2026-12-16 19:01:03.467047',9);
/*!40000 ALTER TABLE `notificacion` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `orden_pago`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `orden_pago` (
  `id_orden` int(11) NOT NULL AUTO_INCREMENT,
  `clave` uuid NOT NULL,
  `modo` varchar(8) NOT NULL,
  `mp_id` varchar(60) DEFAULT NULL,
  `checkout_url` varchar(1000) NOT NULL,
  `estado` varchar(40) NOT NULL,
  `payload` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`payload`)),
  `creada` datetime(6) NOT NULL,
  `actualizada` datetime(6) NOT NULL,
  `id_pago` int(11) NOT NULL,
  PRIMARY KEY (`id_orden`),
  UNIQUE KEY `clave` (`clave`),
  UNIQUE KEY `mp_id` (`mp_id`),
  KEY `orden_pago_id_pago_59bf4344_fk_pago_membresia_id_pago` (`id_pago`),
  CONSTRAINT `orden_pago_id_pago_59bf4344_fk_pago_membresia_id_pago` FOREIGN KEY (`id_pago`) REFERENCES `pago_membresia` (`id_pago`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `orden_pago` WRITE;
/*!40000 ALTER TABLE `orden_pago` DISABLE KEYS */;
/*!40000 ALTER TABLE `orden_pago` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `pago_membresia`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `pago_membresia` (
  `id_pago` int(11) NOT NULL AUTO_INCREMENT,
  `tipo` varchar(15) NOT NULL,
  `periodo` date NOT NULL,
  `monto` int(10) unsigned NOT NULL CHECK (`monto` >= 0),
  `pasarela` varchar(20) NOT NULL,
  `id_transaccion_pasarela` varchar(60) DEFAULT NULL,
  `estado` varchar(10) NOT NULL,
  `fecha_pago` datetime(6) NOT NULL,
  `id_plan` int(11) NOT NULL,
  `id_suscripcion` int(11) NOT NULL,
  `en_revision` tinyint(1) NOT NULL,
  `referencia` uuid NOT NULL,
  PRIMARY KEY (`id_pago`),
  UNIQUE KEY `pago_membresia_referencia_ab7d6d2d_uniq` (`referencia`),
  UNIQUE KEY `id_transaccion_pasarela` (`id_transaccion_pasarela`),
  KEY `idx_pago_estado_periodo` (`estado`,`periodo`),
  KEY `pago_membresia_id_plan_120b64fa_fk_plan_id_plan` (`id_plan`),
  KEY `pago_membresia_id_suscripcion_cd86dc06_fk_suscripci` (`id_suscripcion`),
  CONSTRAINT `pago_membresia_id_plan_120b64fa_fk_plan_id_plan` FOREIGN KEY (`id_plan`) REFERENCES `plan` (`id_plan`),
  CONSTRAINT `pago_membresia_id_suscripcion_cd86dc06_fk_suscripci` FOREIGN KEY (`id_suscripcion`) REFERENCES `suscripcion` (`id_suscripcion`),
  CONSTRAINT `chk_pago_tipo` CHECK (`tipo` in ('NUEVA','RENOVACION','CAMBIO_PLAN')),
  CONSTRAINT `chk_pago_estado` CHECK (`estado` in ('APROBADO','RECHAZADO','PENDIENTE')),
  CONSTRAINT `chk_pago_monto` CHECK (`monto` > 0)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `pago_membresia` WRITE;
/*!40000 ALTER TABLE `pago_membresia` DISABLE KEYS */;
INSERT INTO `pago_membresia` VALUES
(1,'NUEVA','2026-11-26',119990,'SIMULADA','DEMO-1','APROBADO','2026-11-26 19:01:03.042790',2,1,0,'20e3b4ee-ee4a-4269-9900-2015fe65d170'),
(2,'NUEVA','2026-11-26',24990,'SIMULADA','DEMO-2','APROBADO','2026-11-26 19:01:03.044195',1,2,0,'bf5fb0d3-90fe-4ee8-af7d-3a9b992a5d50'),
(3,'NUEVA','2026-11-26',24990,'SIMULADA','DEMO-3','APROBADO','2026-11-26 19:01:03.045224',1,3,0,'8a456203-6922-4782-b3f7-4fd3010a83e0'),
(4,'NUEVA','2026-11-26',24990,'SIMULADA','DEMO-4','APROBADO','2026-11-26 19:01:03.046328',1,4,0,'4382597f-e3d3-4536-a2f2-08676e78a989');
/*!40000 ALTER TABLE `pago_membresia` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `perfil_emprendedor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `perfil_emprendedor` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `razon_social` varchar(200) NOT NULL,
  `rut` varchar(12) NOT NULL,
  `registro_sernatur` varchar(60) NOT NULL,
  `telefono_contacto` varchar(20) NOT NULL,
  `correo_contacto` varchar(254) NOT NULL,
  `banco` longtext NOT NULL,
  `tipo_cuenta` longtext NOT NULL,
  `numero_cuenta` longtext NOT NULL,
  `titular` longtext NOT NULL,
  `rut_titular` longtext NOT NULL,
  `terminos_prestador_version` varchar(10) NOT NULL,
  `terminos_prestador_aceptados_en` datetime(6) DEFAULT NULL,
  `compromiso_calidad_aceptado_en` datetime(6) DEFAULT NULL,
  `creado_en` datetime(6) NOT NULL,
  `actualizado_en` datetime(6) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `perfil_emprendedor_usuario_id_cb86aa14_fk_usuario_id_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `perfil_emprendedor` WRITE;
/*!40000 ALTER TABLE `perfil_emprendedor` DISABLE KEYS */;
INSERT INTO `perfil_emprendedor` VALUES
(1,'Cabañas Bosque Nativo SpA','','','+56922222222','cabanas@demo.biotour.cl','gAAAAABrIt_urJwOYQqUzV6z76HkFXyPelj1h2cHxZdVOOVId5-KXG5OFuqiQRC8vljb-nx2MX2Hxh5lkwVDXl7lk4iEu7XpuA==','gAAAAABrIt_ukusCbeN69TbR7dAG1kkaZZIPcMtm_lzy5YG6mO4VliSd6ITfSCJ5cg_m0z0UcFxaPuMDj2SIubewPSFYaR1sqEsPfeZGHGmUw4ueKf08AgQ=','gAAAAABrIt_uKOgvVCTjGA3SDPMV3tC4gDZSswuZg2YpOSIXtj5dlf7rE1jSvTdsLCffOwDXldtilh_QffCc504o_I8Rc4Oz7Q==','gAAAAABrIt_uUeE2lfYutQri2e_f7j1XKHJ6M1hBoD8jEuSKQEK23Dve8_n8Uydn-iP-5WG0qKW7oZvQUFcufViVj6jbm9ll1A==','gAAAAABrIt_umiLc5nFlXCWm0WGfCvNh9vGxXlXKjkobIwHSOgmxDlbdJeAcFvtkP0PXczsofqE3OM2R38vy6RyYI4G0JDS9Vg==','1.0','2026-12-16 19:01:02.703625','2026-12-16 19:01:02.703625','2026-12-16 19:01:02.704998','2026-12-16 19:01:02.705004',4),
(2,'Aventura Antuco Ltda.','','','+56933333333','canopy@demo.biotour.cl','gAAAAABrIt_uWv9DgL9NtN8DdqnHqk6PWqhEHS-xGa6kctz_qs1-dyCrn6WbUmRLtgNWiQCQP_K9zGk5O0l_zKtQTTKYGM08kA==','gAAAAABrIt_uzLXef893fk5vuphsFoAbiuI1CEUPhveoLMXm6wecMzEUV-1hXppV5oy4vbgoIsxIrmrYDz-rKq6ifZUnzTRUeoGn5Hxjc73dk39Zg1oJH0w=','gAAAAABrIt_uumV4N_CH5NU9oCRCDuwAssFEh_63ZVBz3i6-I_1Ivs_OUfNWTfrRqgVvDz4LFOtKV_BKdM4mA5s1OPz81NGAOw==','gAAAAABrIt_uZ_BkIkjxTHfGSidiIkdVpkDeVeyx4K03xrN3awPa_GqXVilyjktkn9yiGo4_oYl6UP4qt5xFlloi1DcUdZ8Zlg==','gAAAAABrIt_uRAz3hjKh4NmTAh0PUFtsihpsRgeYJPOYlyrS4PQW1n43UNFFynhDbBf22X1--8zAU4aJIKOz5-NRevL0e9oG_A==','1.0','2026-12-16 19:01:02.802418','2026-12-16 19:01:02.802418','2026-12-16 19:01:02.802702','2026-12-16 19:01:02.802706',5),
(3,'Pedro Sandoval','','','+56944444444','camping@demo.biotour.cl','gAAAAABrIt_uOpCOQk4w4g90pg_6vPXjAGOmbQ8ameW2JkzFqviXqSnS9e6ni7HkDmXnLFaxHcqb6veUFVYDe-cJwfchocQ6mw==','gAAAAABrIt_uJMYGJjUv7VKf3R54TK85i6BCliV1i-5mtGVUs9xasaOg9GtFtbZd5wsjtENsO3GfEeT7xDNJK7HfontjIGUMfcZshUyd55odp-8VMThhuCY=','gAAAAABrIt_u2nVad673tj3HNv-N9BeidKkN_CIS-qxPTJGfLdmysw7U2Q5g9CtKPANYkviFdtuh_gSk9f7oqGsK8sYbOye7sg==','gAAAAABrIt_usGtgivqFo6DbqbcyO4GjwfNWJgvJaQEW1njmDB7eCw6T-tROFOB3jMdOC8-l56VvsUvRtUdOg-TDsFZwXK2agQ==','gAAAAABrIt_u1wODb4NgxCYEkhiUl8CtkgN0M5CogJm4hCT5fL9BOGGxo4_JmsplioL_RXtsWo2gi89CZPkr5e5zzCRDBnxCnA==','1.0','2026-12-16 19:01:02.877690','2026-12-16 19:01:02.877690','2026-12-16 19:01:02.878066','2026-12-16 19:01:02.878070',6),
(4,'Refugio Volcán Antuco SpA','','','+56955555555','refugio@demo.biotour.cl','gAAAAABrIt_uxe5cXNHfCaC3oUNCtKX8kiwrJH6vlcHUKEp8X2y-WjkisN6PJTcqCN59PyfPySMohMxWahAwQOFx3QTDz0AZ-w==','gAAAAABrIt_uX9k-7xXjHqqIf9TXLV-lK9q-LfMuuSYO8ViK-5mQ9YtAqfbsC-sHy4TuiZEg_tYPRbejlNvIJXwkmrbWZaY5kZgE8avOjNLfxtc4hspm83Q=','gAAAAABrIt_ut_PLgInYBuGIyWXevLm3y9lTqL2r3B0Aw_0ft6GPYO1OJOJoKa5N53RZFSMyJohtAp8AMBBDI6wv_VW8Gm3wCA==','gAAAAABrIt_uD_JtbJVBW9THAiAx_M39uh5R2U8IqJLpvoiKjd-2bf54hNXSaPltLNHAGy1AI8emj1gXLJaXWpjWUvGiq7Ip6G2GEmVQHVcSSqbutH8_voM=','gAAAAABrIt_uGrRm74fTOFwEVGEAh3kBK3nSRt8SnKA6xYRF4ZY2EhFA9BDQlWg3bxyFJwar8W42HRIR-WL_tPgNeD-Kyq8UTg==','1.0','2026-12-16 19:01:02.958951','2026-12-16 19:01:02.958951','2026-12-16 19:01:02.959466','2026-12-16 19:01:02.959471',7),
(5,'Hostal Las Araucarias','','','+56966666666','hostal@demo.biotour.cl','gAAAAABrIt_v57x-9QakjhFR_Jozfe9iSJUJ2ElA0YO3C6v0k4UMS-9HNFtHR8uHizbN8eb4LChbfKIcAlwpUdGE0Tls7ntkmg==','gAAAAABrIt_vvILKs0j6dZBpqU1QElqYzLrCnu-wrbAwPw7fpsR0JzhB07QvTEGoDZHhR6AGBZi4znKq3RJyklXmfqauO4kvJkGwIenAqrdxJiwEoCGIAOg=','gAAAAABrIt_vNJGNNs7kYPrWpCd52UmwBjn7Qy2NfEQoE70iPJbTx9urHtrtb2Tl3QSdrUE1H-XpV6WKiR32RJWTv7y8DbAWyQ==','gAAAAABrIt_vbkqoTY5A4GW0_MahAyI2r8ssQpkL9mUFe8pRutZ0UgWVVXzMnMDeZnqo4qlkZNKbTViekIrR51phBjsHmbDk8KsMEH2l0BmKp0uKJ4da6as=','gAAAAABrIt_v8E60T_8_xF5FljMrxEpA3zNj24w0dvZARAGk4_ZDDTVXiWpbbl-xoFVNiV_-ARXscCl8Uc8qjgfti6Dcm0_Csw==','1.0','2026-12-16 19:01:03.030395','2026-12-16 19:01:03.030395','2026-12-16 19:01:03.030626','2026-12-16 19:01:03.030630',8),
(6,'Luis Pezo','','','+56981234567','cabalgatas@demo.biotour.cl','gAAAAABrIt_v6xDi2UeU-XmXIRCNs-bnURvmh73jNd2LRU_uSE9VnEiE4463Z-qiPGVS2Ywgsk9AY8rf0VQ10WvYoxvxoJCYWw==','gAAAAABrIt_vyXBGAQTyYk9UBUoXxMXx3yeuSp4tyIUThz8twLcsSpKgviZvRKVwbRe7TpsV-RYPvwutbQwNs7VUO8Hx2kiTNSb4Acpkd4uk2T9ICGVGLZE=','gAAAAABrIt_vQ8ac421-xxViTp1QqkPqk1q4mu1X711lroErnfsIscwcNRXJ7QP6LdajUUmrvY2gpJmjsmv74tGtifUOviiMag==','gAAAAABrIt_vPdtD92Cl0tqBxZ0bUwZi1oug361uquANQnKxpRkkqN2S5okKZlt5P8_evKfY_ZtGufZOZJBRf6_VaNDrPENXhQ==','gAAAAABrIt_vYFl65EVgG3ex-7IjtSvlOWnP5mp0Po2P9ovqunOZ5omF7VxoHo-Fu3qef5T83eT8bWsXKJOA-lqe7YFGL6Rx3w==','1.0','2026-12-16 19:01:03.531808','2026-12-16 19:01:03.531808','2026-12-16 19:01:03.532081','2026-12-16 19:01:03.532090',14);
/*!40000 ALTER TABLE `perfil_emprendedor` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `plan`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `plan` (
  `id_plan` int(11) NOT NULL AUTO_INCREMENT,
  `codigo` varchar(2) NOT NULL,
  `nombre` varchar(40) NOT NULL,
  `precio_mensual` int(10) unsigned DEFAULT NULL CHECK (`precio_mensual` >= 0),
  `dias_prueba` smallint(5) unsigned NOT NULL CHECK (`dias_prueba` >= 0),
  `descripcion` longtext DEFAULT NULL,
  `activo` tinyint(1) NOT NULL,
  `beneficios` longtext NOT NULL,
  `orden` smallint(5) unsigned NOT NULL CHECK (`orden` >= 0),
  PRIMARY KEY (`id_plan`),
  UNIQUE KEY `codigo` (`codigo`),
  UNIQUE KEY `nombre` (`nombre`),
  CONSTRAINT `chk_plan_precio` CHECK (`precio_mensual` is null or `precio_mensual` > 0)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `plan` WRITE;
/*!40000 ALTER TABLE `plan` DISABLE KEYS */;
INSERT INTO `plan` VALUES
(1,'P1','Presencia Digital',24990,15,'Perfil completo, gestión de reservas y mayor visibilidad. Sin costo de comisión.',1,'Perfil completo: galería de fotos, descripción, servicios, ubicación y más.\nGestiona tus reservas: recibe, confirma y administra tus reservas desde tu calendario.\nMayor visibilidad: sé parte de la red turística de BioTour y llega a más viajeros.\nSin costo de comisión: recibe el 100 % del valor de tus reservas.',1),
(2,'P2','Impulso BioTour',119990,15,'Todo lo del Plan 1 más un video mensual de difusión en las redes de BioTour.',1,'Todo lo del Plan 1: tu perfil, gestión de reservas, calendario y 0 % de comisión.\n1 video mensual: producción y difusión de tu emprendimiento en las redes de BioTour (Instagram, Facebook, YouTube y TikTok).\nMayor alcance y reservas: aumenta tu visibilidad, genera confianza y atrae más clientes.',2),
(3,'P3','BioTour a tu Medida',NULL,15,'Solución personalizada que se conversa con BioTour.',1,'Estrategia personalizada: diseñamos junto a ti un plan según tus objetivos y temporada.\nMayor producción audiovisual: más videos, reels o coberturas especiales (según tus necesidades).\nCampañas de alto impacto: difusión destacada en la plataforma y en nuestras redes.\nAcompañamiento continuo: asesoría estratégica y seguimiento para mejorar tus resultados.',3);
/*!40000 ALTER TABLE `plan` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `politica_cancelacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `politica_cancelacion` (
  `id_politica` int(11) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(20) NOT NULL,
  `descripcion` longtext DEFAULT NULL,
  PRIMARY KEY (`id_politica`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `politica_cancelacion` WRITE;
/*!40000 ALTER TABLE `politica_cancelacion` DISABLE KEYS */;
INSERT INTO `politica_cancelacion` VALUES
(1,'Flexible','Mayor flexibilidad para el viajero, favoreciendo la confianza y la decisión de reserva.'),
(2,'Moderada','Equilibrio entre la flexibilidad del viajero y la planificación del prestador turístico.'),
(3,'Estricta','Mayor protección para el prestador turístico frente a cancelaciones cercanas a la fecha reservada.');
/*!40000 ALTER TABLE `politica_cancelacion` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `registro_actividad`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `registro_actividad` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `rol` varchar(15) NOT NULL,
  `accion` varchar(60) NOT NULL,
  `entidad` varchar(40) NOT NULL,
  `entidad_id` bigint(20) unsigned DEFAULT NULL CHECK (`entidad_id` >= 0),
  `detalle` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`detalle`)),
  `ip` char(39) DEFAULT NULL,
  `fecha` datetime(6) NOT NULL,
  `usuario_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `registro_actividad_usuario_id_0ed607e9_fk_usuario_id_usuario` (`usuario_id`),
  KEY `actividad_accion_idx` (`accion`,`fecha` DESC),
  KEY `actividad_entidad_idx` (`entidad`,`entidad_id`),
  CONSTRAINT `registro_actividad_usuario_id_0ed607e9_fk_usuario_id_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `registro_actividad` WRITE;
/*!40000 ALTER TABLE `registro_actividad` DISABLE KEYS */;
/*!40000 ALTER TABLE `registro_actividad` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `registro_busqueda`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `registro_busqueda` (
  `id_busqueda` bigint(20) NOT NULL AUTO_INCREMENT,
  `intereses` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`intereses`)),
  `presupuesto_max` int(10) unsigned DEFAULT NULL CHECK (`presupuesto_max` >= 0),
  `personas` smallint(5) unsigned DEFAULT NULL CHECK (`personas` >= 0),
  `cantidad_resultados` int(10) unsigned NOT NULL CHECK (`cantidad_resultados` >= 0),
  `fecha_hora` datetime(6) NOT NULL,
  `id_categoria` int(11) DEFAULT NULL,
  `id_comuna` int(11) DEFAULT NULL,
  PRIMARY KEY (`id_busqueda`),
  KEY `registro_busqueda_id_categoria_0f759de0_fk_categoria` (`id_categoria`),
  KEY `registro_busqueda_id_comuna_5dd6826a_fk_comuna_id_comuna` (`id_comuna`),
  KEY `registro_busqueda_fecha_hora_1b505068` (`fecha_hora`),
  CONSTRAINT `registro_busqueda_id_categoria_0f759de0_fk_categoria` FOREIGN KEY (`id_categoria`) REFERENCES `categoria` (`id_categoria`),
  CONSTRAINT `registro_busqueda_id_comuna_5dd6826a_fk_comuna_id_comuna` FOREIGN KEY (`id_comuna`) REFERENCES `comuna` (`id_comuna`)
) ENGINE=InnoDB AUTO_INCREMENT=40 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `registro_busqueda` WRITE;
/*!40000 ALTER TABLE `registro_busqueda` DISABLE KEYS */;
INSERT INTO `registro_busqueda` VALUES
(1,'[\"Naturaleza\", \"Vida de campo\"]',99999,2,0,'2026-12-16 19:01:03.560895',NULL,15),
(2,'[\"Naturaleza\", \"Vida de campo\"]',99999,3,1,'2026-12-15 19:01:03.560923',1,15),
(3,'[\"Naturaleza\", \"Vida de campo\"]',99999,4,2,'2026-12-14 19:01:03.560938',NULL,15),
(4,'[\"Naturaleza\", \"Vida de campo\"]',99999,5,3,'2026-12-13 19:01:03.560947',1,15),
(5,'[\"Naturaleza\", \"Vida de campo\"]',99999,2,4,'2026-12-12 19:01:03.560954',NULL,15),
(6,'[\"Naturaleza\", \"Vida de campo\"]',99999,3,0,'2026-12-11 19:01:03.560961',1,15),
(7,'[\"Naturaleza\", \"Vida de campo\"]',99999,4,1,'2026-12-10 19:01:03.560968',NULL,15),
(8,'[\"Naturaleza\", \"Vida de campo\"]',99999,5,2,'2026-12-09 19:01:03.560975',1,15),
(9,'[\"Naturaleza\", \"Vida de campo\"]',99999,2,3,'2026-12-08 19:01:03.560982',NULL,15),
(10,'[\"Aventura\", \"Naturaleza\"]',99999,2,0,'2026-12-16 19:01:03.560991',NULL,1),
(11,'[\"Aventura\", \"Naturaleza\"]',99999,3,1,'2026-12-15 19:01:03.560998',1,1),
(12,'[\"Aventura\", \"Naturaleza\"]',99999,4,2,'2026-12-14 19:01:03.561005',NULL,1),
(13,'[\"Aventura\", \"Naturaleza\"]',99999,5,3,'2026-12-13 19:01:03.561012',1,1),
(14,'[\"Aventura\", \"Naturaleza\"]',99999,2,4,'2026-12-12 19:01:03.561019',NULL,1),
(15,'[\"Aventura\", \"Naturaleza\"]',99999,3,0,'2026-12-11 19:01:03.561025',1,1),
(16,'[\"Aventura\", \"Naturaleza\"]',99999,4,1,'2026-12-10 19:01:03.561032',NULL,1),
(17,'[\"Aventura\", \"Naturaleza\"]',99999,5,2,'2026-12-09 19:01:03.561039',1,1),
(18,'[\"Naturaleza\", \"Fotograf\\u00eda\"]',99999,2,0,'2026-12-16 19:01:03.561046',NULL,3),
(19,'[\"Naturaleza\", \"Fotograf\\u00eda\"]',99999,3,1,'2026-12-15 19:01:03.561054',1,3),
(20,'[\"Naturaleza\", \"Fotograf\\u00eda\"]',99999,4,2,'2026-12-14 19:01:03.561061',NULL,3),
(21,'[\"Naturaleza\", \"Fotograf\\u00eda\"]',99999,5,3,'2026-12-13 19:01:03.561068',1,3),
(22,'[\"Naturaleza\", \"Fotograf\\u00eda\"]',99999,2,4,'2026-12-12 19:01:03.561074',NULL,3),
(23,'[\"Naturaleza\", \"Fotograf\\u00eda\"]',99999,3,0,'2026-12-11 19:01:03.561081',1,3),
(24,'[\"Naturaleza\", \"Fotograf\\u00eda\"]',99999,4,1,'2026-12-10 19:01:03.561088',NULL,3),
(25,'[\"Naturaleza\", \"Aventura\"]',99999,2,0,'2026-12-16 19:01:03.561096',NULL,1),
(26,'[\"Naturaleza\", \"Aventura\"]',99999,3,1,'2026-12-15 19:01:03.561108',1,1),
(27,'[\"Naturaleza\", \"Aventura\"]',99999,4,2,'2026-12-14 19:01:03.561115',NULL,1),
(28,'[\"Naturaleza\", \"Aventura\"]',99999,5,3,'2026-12-13 19:01:03.561122',1,1),
(29,'[\"Naturaleza\", \"Aventura\"]',99999,2,4,'2026-12-12 19:01:03.561129',NULL,1),
(30,'[\"Naturaleza\", \"Aventura\"]',99999,3,0,'2026-12-11 19:01:03.561136',1,1),
(31,'[\"Gastronom\\u00eda\", \"Cultura local\"]',99999,2,0,'2026-12-16 19:01:03.561143',NULL,3),
(32,'[\"Gastronom\\u00eda\", \"Cultura local\"]',99999,3,1,'2026-12-15 19:01:03.561150',1,3),
(33,'[\"Gastronom\\u00eda\", \"Cultura local\"]',99999,4,2,'2026-12-14 19:01:03.561162',NULL,3),
(34,'[\"Gastronom\\u00eda\", \"Cultura local\"]',99999,5,3,'2026-12-13 19:01:03.561169',1,3),
(35,'[\"Gastronom\\u00eda\", \"Cultura local\"]',99999,2,4,'2026-12-12 19:01:03.561176',NULL,3),
(36,'[\"Vida de campo\", \"Aventura\"]',99999,2,0,'2026-12-16 19:01:03.561183',NULL,1),
(37,'[\"Vida de campo\", \"Aventura\"]',99999,3,1,'2026-12-15 19:01:03.561189',1,1),
(38,'[\"Vida de campo\", \"Aventura\"]',99999,4,2,'2026-12-14 19:01:03.561196',NULL,1),
(39,'[\"Vida de campo\", \"Aventura\"]',99999,5,3,'2026-12-13 19:01:03.561203',1,1);
/*!40000 ALTER TABLE `registro_busqueda` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `registro_visita`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `registro_visita` (
  `id_visita` bigint(20) NOT NULL AUTO_INCREMENT,
  `idioma` varchar(2) DEFAULT NULL,
  `fecha_hora` datetime(6) NOT NULL,
  `id_comuna` int(11) DEFAULT NULL,
  `id_emprendimiento` int(11) DEFAULT NULL,
  PRIMARY KEY (`id_visita`),
  KEY `registro_visita_id_comuna_831ca66e_fk_comuna_id_comuna` (`id_comuna`),
  KEY `registro_visita_id_emprendimiento_874cd7fc_fk_emprendim` (`id_emprendimiento`),
  KEY `registro_visita_fecha_hora_25d52e03` (`fecha_hora`),
  CONSTRAINT `registro_visita_id_comuna_831ca66e_fk_comuna_id_comuna` FOREIGN KEY (`id_comuna`) REFERENCES `comuna` (`id_comuna`),
  CONSTRAINT `registro_visita_id_emprendimiento_874cd7fc_fk_emprendim` FOREIGN KEY (`id_emprendimiento`) REFERENCES `emprendimiento` (`id_emprendimiento`)
) ENGINE=InnoDB AUTO_INCREMENT=121 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `registro_visita` WRITE;
/*!40000 ALTER TABLE `registro_visita` DISABLE KEYS */;
INSERT INTO `registro_visita` VALUES
(1,'es','2026-12-16 19:01:03.547392',15,1),
(2,'es','2026-12-15 18:01:03.547420',15,1),
(3,'en','2026-12-14 17:01:03.547432',15,1),
(4,'pt','2026-12-13 16:01:03.547441',15,1),
(5,'es','2026-12-12 15:01:03.547448',15,1),
(6,'es','2026-12-11 14:01:03.547455',15,1),
(7,'en','2026-12-10 13:01:03.547462',15,1),
(8,'pt','2026-12-09 12:01:03.547468',15,1),
(9,'es','2026-12-08 11:01:03.547474',15,1),
(10,'es','2026-12-07 19:01:03.547481',15,1),
(11,'en','2026-12-06 18:01:03.547488',15,1),
(12,'pt','2026-12-05 17:01:03.547495',15,1),
(13,'es','2026-12-04 16:01:03.547502',15,1),
(14,'es','2026-12-03 15:01:03.547509',15,1),
(15,'en','2026-12-16 14:01:03.547516',15,1),
(16,'pt','2026-12-15 13:01:03.547523',15,1),
(17,'es','2026-12-14 12:01:03.547529',15,1),
(18,'es','2026-12-13 11:01:03.547535',15,1),
(19,'en','2026-12-12 19:01:03.547541',15,1),
(20,'pt','2026-12-11 18:01:03.547548',15,1),
(21,'es','2026-12-10 17:01:03.547554',15,1),
(22,'es','2026-12-09 16:01:03.547561',15,1),
(23,'en','2026-12-08 15:01:03.547567',15,1),
(24,'pt','2026-12-07 14:01:03.547574',15,1),
(25,'es','2026-12-06 13:01:03.547580',15,1),
(26,'es','2026-12-05 12:01:03.547586',15,1),
(27,'en','2026-12-04 11:01:03.547592',15,1),
(28,'pt','2026-12-03 19:01:03.547598',15,1),
(29,'es','2026-12-16 18:01:03.547604',15,1),
(30,'es','2026-12-15 17:01:03.547609',15,1),
(31,'es','2026-12-16 19:01:03.550370',1,2),
(32,'es','2026-12-15 18:01:03.550395',1,2),
(33,'en','2026-12-14 17:01:03.550405',1,2),
(34,'pt','2026-12-13 16:01:03.550412',1,2),
(35,'es','2026-12-12 15:01:03.550418',1,2),
(36,'es','2026-12-11 14:01:03.550424',1,2),
(37,'en','2026-12-10 13:01:03.550430',1,2),
(38,'pt','2026-12-09 12:01:03.550437',1,2),
(39,'es','2026-12-08 11:01:03.550442',1,2),
(40,'es','2026-12-07 19:01:03.550449',1,2),
(41,'en','2026-12-06 18:01:03.550456',1,2),
(42,'pt','2026-12-05 17:01:03.550463',1,2),
(43,'es','2026-12-04 16:01:03.550469',1,2),
(44,'es','2026-12-03 15:01:03.550475',1,2),
(45,'en','2026-12-16 14:01:03.550481',1,2),
(46,'pt','2026-12-15 13:01:03.550488',1,2),
(47,'es','2026-12-14 12:01:03.550494',1,2),
(48,'es','2026-12-13 11:01:03.550500',1,2),
(49,'en','2026-12-12 19:01:03.550506',1,2),
(50,'pt','2026-12-11 18:01:03.550512',1,2),
(51,'es','2026-12-10 17:01:03.550518',1,2),
(52,'es','2026-12-09 16:01:03.550525',1,2),
(53,'en','2026-12-08 15:01:03.550531',1,2),
(54,'pt','2026-12-07 14:01:03.550537',1,2),
(55,'es','2026-12-06 13:01:03.550543',1,2),
(56,'es','2026-12-05 12:01:03.550549',1,2),
(57,'es','2026-12-16 19:01:03.552882',3,3),
(58,'es','2026-12-15 18:01:03.552904',3,3),
(59,'en','2026-12-14 17:01:03.552915',3,3),
(60,'pt','2026-12-13 16:01:03.552922',3,3),
(61,'es','2026-12-12 15:01:03.552928',3,3),
(62,'es','2026-12-11 14:01:03.552934',3,3),
(63,'en','2026-12-10 13:01:03.552941',3,3),
(64,'pt','2026-12-09 12:01:03.552947',3,3),
(65,'es','2026-12-08 11:01:03.552953',3,3),
(66,'es','2026-12-07 19:01:03.552959',3,3),
(67,'en','2026-12-06 18:01:03.552967',3,3),
(68,'pt','2026-12-05 17:01:03.552973',3,3),
(69,'es','2026-12-04 16:01:03.552979',3,3),
(70,'es','2026-12-03 15:01:03.552986',3,3),
(71,'en','2026-12-16 14:01:03.552993',3,3),
(72,'pt','2026-12-15 13:01:03.553001',3,3),
(73,'es','2026-12-14 12:01:03.553008',3,3),
(74,'es','2026-12-13 11:01:03.553014',3,3),
(75,'en','2026-12-12 19:01:03.553020',3,3),
(76,'pt','2026-12-11 18:01:03.553026',3,3),
(77,'es','2026-12-10 17:01:03.553032',3,3),
(78,'es','2026-12-09 16:01:03.553038',3,3),
(79,'es','2026-12-16 19:01:03.555554',1,4),
(80,'es','2026-12-15 18:01:03.555578',1,4),
(81,'en','2026-12-14 17:01:03.555589',1,4),
(82,'pt','2026-12-13 16:01:03.555596',1,4),
(83,'es','2026-12-12 15:01:03.555603',1,4),
(84,'es','2026-12-11 14:01:03.555609',1,4),
(85,'en','2026-12-10 13:01:03.555615',1,4),
(86,'pt','2026-12-09 12:01:03.555622',1,4),
(87,'es','2026-12-08 11:01:03.555628',1,4),
(88,'es','2026-12-07 19:01:03.555634',1,4),
(89,'en','2026-12-06 18:01:03.555641',1,4),
(90,'pt','2026-12-05 17:01:03.555647',1,4),
(91,'es','2026-12-04 16:01:03.555654',1,4),
(92,'es','2026-12-03 15:01:03.555660',1,4),
(93,'en','2026-12-16 14:01:03.555667',1,4),
(94,'pt','2026-12-15 13:01:03.555674',1,4),
(95,'es','2026-12-14 12:01:03.555680',1,4),
(96,'es','2026-12-13 11:01:03.555686',1,4),
(97,'es','2026-12-16 19:01:03.557884',3,5),
(98,'es','2026-12-15 18:01:03.557907',3,5),
(99,'en','2026-12-14 17:01:03.557917',3,5),
(100,'pt','2026-12-13 16:01:03.557930',3,5),
(101,'es','2026-12-12 15:01:03.557936',3,5),
(102,'es','2026-12-11 14:01:03.557942',3,5),
(103,'en','2026-12-10 13:01:03.557949',3,5),
(104,'pt','2026-12-09 12:01:03.557955',3,5),
(105,'es','2026-12-08 11:01:03.557962',3,5),
(106,'es','2026-12-07 19:01:03.557969',3,5),
(107,'en','2026-12-06 18:01:03.557976',3,5),
(108,'pt','2026-12-05 17:01:03.557982',3,5),
(109,'es','2026-12-04 16:01:03.557989',3,5),
(110,'es','2026-12-03 15:01:03.557995',3,5),
(111,'es','2026-12-16 19:01:03.560121',1,6),
(112,'es','2026-12-15 18:01:03.560142',1,6),
(113,'en','2026-12-14 17:01:03.560153',1,6),
(114,'pt','2026-12-13 16:01:03.560160',1,6),
(115,'es','2026-12-12 15:01:03.560167',1,6),
(116,'es','2026-12-11 14:01:03.560173',1,6),
(117,'en','2026-12-10 13:01:03.560179',1,6),
(118,'pt','2026-12-09 12:01:03.560186',1,6),
(119,'es','2026-12-08 11:01:03.560192',1,6),
(120,'es','2026-12-07 19:01:03.560199',1,6);
/*!40000 ALTER TABLE `registro_visita` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `resena`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `resena` (
  `id_resena` int(11) NOT NULL AUTO_INCREMENT,
  `id_reserva_externa` varchar(40) NOT NULL,
  `nombre_viajero` varchar(60) NOT NULL,
  `calificacion` smallint(5) unsigned NOT NULL CHECK (`calificacion` >= 0),
  `comentario` longtext NOT NULL,
  `estado` varchar(10) NOT NULL,
  `motivo_rechazo` varchar(200) DEFAULT NULL,
  `fecha_recepcion` datetime(6) NOT NULL,
  `fecha_moderacion` datetime(6) DEFAULT NULL,
  `id_admin_moderador` int(11) DEFAULT NULL,
  `id_emprendimiento` int(11) NOT NULL,
  PRIMARY KEY (`id_resena`),
  UNIQUE KEY `id_reserva_externa` (`id_reserva_externa`),
  KEY `resena_id_admin_moderador_45433de8_fk_usuario_id_usuario` (`id_admin_moderador`),
  KEY `resena_id_emprendimiento_71f2ee05_fk_emprendim` (`id_emprendimiento`),
  KEY `idx_resena_estado_fecha` (`estado`,`fecha_recepcion`),
  CONSTRAINT `resena_id_admin_moderador_45433de8_fk_usuario_id_usuario` FOREIGN KEY (`id_admin_moderador`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `resena_id_emprendimiento_71f2ee05_fk_emprendim` FOREIGN KEY (`id_emprendimiento`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `chk_resena_calificacion` CHECK (`calificacion` >= 1 and `calificacion` <= 5),
  CONSTRAINT `chk_resena_estado` CHECK (`estado` in ('PENDIENTE','PUBLICADA','RECHAZADA'))
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `resena` WRITE;
/*!40000 ALTER TABLE `resena` DISABLE KEYS */;
INSERT INTO `resena` VALUES
(1,'BT-2026-008','Alex V.',5,'Hermoso lugar, la tinaja fue lo mejor.','PUBLICADA',NULL,'2026-12-16 19:01:03.063839','2026-12-16 19:01:03.064846',1,1),
(2,'BT-2026-009','Camila R.',4,'Muy limpio y tranquilo.','PUBLICADA',NULL,'2026-12-16 19:01:03.071505','2026-12-16 19:01:03.072169',1,1),
(3,'BT-2026-010','Alex V.',5,'','PUBLICADA',NULL,'2026-12-16 19:01:03.077868','2026-12-16 19:01:03.078501',1,1),
(4,'BT-2026-011','Camila R.',3,'Bien, aunque el camino estaba difícil.','PENDIENTE',NULL,'2026-12-16 19:01:03.084055',NULL,NULL,1),
(5,'BT-2026-012','Alex V.',5,'Adrenalina pura y guías muy atentos.','PUBLICADA',NULL,'2026-12-16 19:01:03.087244','2026-12-16 19:01:03.087844',1,2),
(6,'BT-2026-013','Camila R.',4,'Corto pero entretenido.','PUBLICADA',NULL,'2026-12-16 19:01:03.093438','2026-12-16 19:01:03.094084',1,2),
(7,'BT-2026-015','Jorge M.',5,'Cabaña limpia y muy buena atención. Volveremos.','PUBLICADA',NULL,'2026-12-16 19:01:03.421301','2026-12-16 19:01:03.421930',1,4),
(8,'BT-2026-016','Valentina S.',1,'La cabaña estaba sucia y nadie nos recibió al llegar.','PUBLICADA',NULL,'2026-12-16 19:01:03.427297','2026-12-16 19:01:03.427885',1,4),
(9,'BT-2026-017','Matías P.',2,'No había agua caliente y el desayuno no era lo ofrecido.','PUBLICADA',NULL,'2026-12-16 19:01:03.433102','2026-12-16 19:01:03.433656',1,4),
(10,'BT-2026-018','Daniela R.',1,'Cancelaron nuestra actividad sin aviso y no respondieron.','PUBLICADA',NULL,'2026-12-16 19:01:03.438626','2026-12-16 19:01:03.439196',1,4),
(11,'BT-2026-019','Tomás V.',1,'Nos cobraron un servicio que no se entregó.','PUBLICADA',NULL,'2026-12-16 19:01:03.444097','2026-12-16 19:01:03.445840',1,4),
(12,'BT-2026-020','Jorge M.',3,'Pésimos. Escríbanme al +56 9 1234 5678 y les cuento todo.','RECHAZADA','Publica datos personales (número de teléfono)','2026-12-16 19:01:03.465452','2026-12-16 19:01:03.466104',1,4);
/*!40000 ALTER TABLE `resena` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `reserva`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `reserva` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `codigo` varchar(20) NOT NULL,
  `fecha_inicio` date NOT NULL,
  `fecha_fin` date NOT NULL,
  `cantidad_personas` smallint(5) unsigned NOT NULL CHECK (`cantidad_personas` >= 0),
  `precio_unitario` int(10) unsigned NOT NULL CHECK (`precio_unitario` >= 0),
  `tipo_precio` varchar(18) NOT NULL,
  `politica_cancelacion` varchar(10) NOT NULL,
  `hora_inicio_servicio` time(6) NOT NULL,
  `subtotal_modalidad` int(10) unsigned NOT NULL CHECK (`subtotal_modalidad` >= 0),
  `total_adicionales` int(10) unsigned NOT NULL CHECK (`total_adicionales` >= 0),
  `total_estimado` int(10) unsigned NOT NULL CHECK (`total_estimado` >= 0),
  `mensaje_viajero` varchar(500) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `motivo_rechazo` longtext NOT NULL,
  `respondida_en` datetime(6) DEFAULT NULL,
  `cancelada_en` datetime(6) DEFAULT NULL,
  `motivo_cancelacion` longtext NOT NULL,
  `porcentaje_devolucion` smallint(5) unsigned DEFAULT NULL CHECK (`porcentaje_devolucion` >= 0),
  `estado_reembolso` varchar(10) NOT NULL,
  `reembolso_marcado_en` datetime(6) DEFAULT NULL,
  `pago_recibido` tinyint(1) NOT NULL,
  `pago_recibido_en` datetime(6) DEFAULT NULL,
  `creada_en` datetime(6) NOT NULL,
  `actualizada_en` datetime(6) NOT NULL,
  `modalidad_id` bigint(20) NOT NULL,
  `viajero_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `codigo` (`codigo`),
  KEY `res_modalidad_estado_idx` (`modalidad_id`,`estado`),
  KEY `res_viajero_creada_idx` (`viajero_id`,`creada_en`),
  KEY `res_estado_inicio_idx` (`estado`,`fecha_inicio`),
  CONSTRAINT `reserva_modalidad_id_18635f56_fk_modalidad_id` FOREIGN KEY (`modalidad_id`) REFERENCES `modalidad` (`id`),
  CONSTRAINT `reserva_viajero_id_3deb29c4_fk_usuario_id_usuario` FOREIGN KEY (`viajero_id`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `res_fechas_validas` CHECK (`fecha_fin` >= `fecha_inicio`),
  CONSTRAINT `res_personas_positivas` CHECK (`cantidad_personas` >= 1),
  CONSTRAINT `res_porcentaje_valido` CHECK (`porcentaje_devolucion` is null or `porcentaje_devolucion` in (0,50,100))
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `reserva` WRITE;
/*!40000 ALTER TABLE `reserva` DISABLE KEYS */;
INSERT INTO `reserva` VALUES
(1,'BT-2026-001','2026-12-31','2027-01-02',4,65000,'POR_NOCHE','MODERADA','15:00:00.000000',130000,15000,145000,'Llegamos cerca de las 18:00.','PENDIENTE','',NULL,NULL,'',NULL,'NO_APLICA',NULL,0,NULL,'2026-12-16 19:01:03.055182','2026-12-16 19:01:03.055190',2,2),
(2,'BT-2026-002','2027-01-01','2027-01-03',3,65000,'POR_NOCHE','MODERADA','15:00:00.000000',130000,0,130000,'','PENDIENTE','',NULL,NULL,'',NULL,'NO_APLICA',NULL,0,NULL,'2026-12-16 19:01:03.056172','2026-12-16 19:01:03.056180',2,3),
(3,'BT-2026-003','2027-01-15','2027-01-17',2,45000,'POR_NOCHE','MODERADA','15:00:00.000000',90000,35000,125000,'','ACEPTADA','','2026-12-16 19:01:03.050915',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.050915','2026-12-16 19:01:03.056856','2026-12-16 19:01:03.056860',1,2),
(4,'BT-2026-004','2026-12-26','2026-12-26',2,18000,'POR_PERSONA','FLEXIBLE','10:00:00.000000',36000,8000,44000,'','ACEPTADA','','2026-12-16 19:01:03.050915',NULL,'',NULL,'NO_APLICA',NULL,0,NULL,'2026-12-16 19:01:03.058297','2026-12-16 19:01:03.058302',6,3),
(5,'BT-2026-005','2027-01-05','2027-01-08',2,12000,'POR_PERSONA_NOCHE','ESTRICTA','15:00:00.000000',72000,0,72000,'','RECHAZADA','Ese fin de semana el camping está cerrado por mantención.','2026-12-16 19:01:03.050915',NULL,'',NULL,'NO_APLICA',NULL,0,NULL,'2026-12-16 19:01:03.059282','2026-12-16 19:01:03.059287',8,2),
(6,'BT-2026-006','2027-01-25','2027-01-26',2,45000,'POR_NOCHE','MODERADA','15:00:00.000000',45000,0,45000,'','CANCELADA_VIAJERO','',NULL,'2026-12-16 19:01:03.050915','',NULL,'NO_APLICA',NULL,0,NULL,'2026-12-16 19:01:03.059898','2026-12-16 19:01:03.059903',1,3),
(7,'BT-2026-007','2026-12-21','2026-12-21',3,12000,'POR_PERSONA','FLEXIBLE','10:00:00.000000',36000,0,36000,'','CANCELADA_PRESTADOR','',NULL,'2026-12-16 19:01:03.050915','Alerta meteorológica por viento.',100,'PENDIENTE',NULL,0,NULL,'2026-12-16 19:01:03.060546','2026-12-16 19:01:03.060551',5,2),
(8,'BT-2026-008','2026-11-26','2026-11-28',4,65000,'POR_NOCHE','MODERADA','15:00:00.000000',130000,0,130000,'','ACEPTADA','','2026-12-16 19:01:03.050915',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.050915','2026-12-16 19:01:03.061191','2026-12-16 19:01:03.061195',2,2),
(9,'BT-2026-009','2026-11-06','2026-11-07',2,45000,'POR_NOCHE','MODERADA','15:00:00.000000',45000,0,45000,'','ACEPTADA','','2026-12-16 19:01:03.050915',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.050915','2026-12-16 19:01:03.069325','2026-12-16 19:01:03.069330',1,3),
(10,'BT-2026-010','2026-10-17','2026-10-19',2,45000,'POR_NOCHE','MODERADA','15:00:00.000000',90000,0,90000,'','ACEPTADA','','2026-12-16 19:01:03.050915',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.050915','2026-12-16 19:01:03.075719','2026-12-16 19:01:03.075723',1,2),
(11,'BT-2026-011','2026-12-08','2026-12-09',3,65000,'POR_NOCHE','MODERADA','15:00:00.000000',65000,0,65000,'','ACEPTADA','','2026-12-16 19:01:03.050915',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.050915','2026-12-16 19:01:03.082139','2026-12-16 19:01:03.082143',2,3),
(12,'BT-2026-012','2026-12-01','2026-12-01',2,18000,'POR_PERSONA','FLEXIBLE','10:00:00.000000',36000,0,36000,'','ACEPTADA','','2026-12-16 19:01:03.050915',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.050915','2026-12-16 19:01:03.085351','2026-12-16 19:01:03.085354',6,2),
(13,'BT-2026-013','2026-11-21','2026-11-21',2,12000,'POR_PERSONA','FLEXIBLE','10:00:00.000000',24000,0,24000,'','ACEPTADA','','2026-12-16 19:01:03.050915',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.050915','2026-12-16 19:01:03.091283','2026-12-16 19:01:03.091287',5,3),
(14,'BT-2026-014','2026-12-13','2026-12-14',2,65000,'POR_NOCHE','MODERADA','15:00:00.000000',65000,0,65000,'','ACEPTADA','','2026-12-16 19:01:03.050915',NULL,'',NULL,'NO_APLICA',NULL,0,NULL,'2026-12-16 19:01:03.097801','2026-12-16 19:01:03.097805',2,3),
(15,'BT-2026-015','2026-10-07','2026-10-09',2,70000,'POR_NOCHE','MODERADA','15:00:00.000000',140000,0,140000,'','ACEPTADA','','2026-12-16 19:01:03.098312',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.098312','2026-12-16 19:01:03.419196','2026-12-16 19:01:03.419201',11,9),
(16,'BT-2026-016','2026-10-17','2026-10-19',2,70000,'POR_NOCHE','MODERADA','15:00:00.000000',140000,0,140000,'','ACEPTADA','','2026-12-16 19:01:03.098312',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.098312','2026-12-16 19:01:03.425450','2026-12-16 19:01:03.425455',11,10),
(17,'BT-2026-017','2026-10-27','2026-10-29',2,70000,'POR_NOCHE','MODERADA','15:00:00.000000',140000,0,140000,'','ACEPTADA','','2026-12-16 19:01:03.098312',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.098312','2026-12-16 19:01:03.431191','2026-12-16 19:01:03.431196',11,11),
(18,'BT-2026-018','2026-11-06','2026-11-08',2,70000,'POR_NOCHE','MODERADA','15:00:00.000000',140000,0,140000,'','ACEPTADA','','2026-12-16 19:01:03.098312',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.098312','2026-12-16 19:01:03.436795','2026-12-16 19:01:03.436800',11,12),
(19,'BT-2026-019','2026-11-16','2026-11-18',2,70000,'POR_NOCHE','MODERADA','15:00:00.000000',140000,0,140000,'','ACEPTADA','','2026-12-16 19:01:03.098312',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.098312','2026-12-16 19:01:03.442290','2026-12-16 19:01:03.442295',11,13),
(20,'BT-2026-020','2026-11-26','2026-11-28',2,70000,'POR_NOCHE','MODERADA','15:00:00.000000',140000,0,140000,'','ACEPTADA','','2026-12-16 19:01:03.098312',NULL,'',NULL,'NO_APLICA',NULL,1,'2026-12-16 19:01:03.098312','2026-12-16 19:01:03.463110','2026-12-16 19:01:03.463115',11,9);
/*!40000 ALTER TABLE `reserva` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `reserva_adicional`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `reserva_adicional` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `cantidad` smallint(5) unsigned NOT NULL CHECK (`cantidad` >= 0),
  `precio_unitario` int(10) unsigned NOT NULL CHECK (`precio_unitario` >= 0),
  `tipo_cobro` varchar(18) NOT NULL,
  `subtotal` int(10) unsigned NOT NULL CHECK (`subtotal` >= 0),
  `adicional_id` bigint(20) NOT NULL,
  `reserva_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `resadic_uniq` (`reserva_id`,`adicional_id`),
  KEY `reserva_adicional_adicional_id_89073875_fk_servicio_adicional_id` (`adicional_id`),
  CONSTRAINT `reserva_adicional_adicional_id_89073875_fk_servicio_adicional_id` FOREIGN KEY (`adicional_id`) REFERENCES `servicio_adicional` (`id`),
  CONSTRAINT `reserva_adicional_reserva_id_f97e1a77_fk_reserva_id` FOREIGN KEY (`reserva_id`) REFERENCES `reserva` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `reserva_adicional` WRITE;
/*!40000 ALTER TABLE `reserva_adicional` DISABLE KEYS */;
INSERT INTO `reserva_adicional` VALUES
(1,1,15000,'POR_RESERVA',15000,1,1),
(2,1,15000,'POR_RESERVA',15000,1,3),
(3,1,5000,'POR_PERSONA_NOCHE',20000,2,3),
(4,1,8000,'POR_UNIDAD',8000,3,4);
/*!40000 ALTER TABLE `reserva_adicional` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `seguimiento_calidad`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `seguimiento_calidad` (
  `id_seguimiento` int(11) NOT NULL AUTO_INCREMENT,
  `calificacion_detectada` decimal(2,1) NOT NULL,
  `fecha_inicio` date NOT NULL,
  `fecha_limite` date NOT NULL,
  `estado` varchar(15) NOT NULL,
  `observacion` longtext DEFAULT NULL,
  `id_emprendimiento` int(11) NOT NULL,
  PRIMARY KEY (`id_seguimiento`),
  KEY `seguimiento_calidad_id_emprendimiento_b3d2c131_fk_emprendim` (`id_emprendimiento`),
  CONSTRAINT `seguimiento_calidad_id_emprendimiento_b3d2c131_fk_emprendim` FOREIGN KEY (`id_emprendimiento`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `chk_seguimiento_estado` CHECK (`estado` in ('EN_SEGUIMIENTO','RECUPERADO','DADO_DE_BAJA')),
  CONSTRAINT `chk_seguimiento_fechas` CHECK (`fecha_limite` >= `fecha_inicio`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `seguimiento_calidad` WRITE;
/*!40000 ALTER TABLE `seguimiento_calidad` DISABLE KEYS */;
INSERT INTO `seguimiento_calidad` VALUES
(1,2.0,'2026-12-16','2027-01-15','EN_SEGUIMIENTO',NULL,4);
/*!40000 ALTER TABLE `seguimiento_calidad` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `servicio_adicional`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `servicio_adicional` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(120) NOT NULL,
  `descripcion` longtext NOT NULL,
  `precio` int(10) unsigned NOT NULL CHECK (`precio` >= 0),
  `tipo_cobro` varchar(18) NOT NULL,
  `cantidad_maxima` smallint(5) unsigned DEFAULT NULL CHECK (`cantidad_maxima` >= 0),
  `activo` tinyint(1) NOT NULL,
  `creado_en` datetime(6) NOT NULL,
  `actualizado_en` datetime(6) NOT NULL,
  `emprendimiento_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `servicio_adicional_emprendimiento_id_83103aef_fk_emprendim` (`emprendimiento_id`),
  CONSTRAINT `servicio_adicional_emprendimiento_id_83103aef_fk_emprendim` FOREIGN KEY (`emprendimiento_id`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `adic_precio_positivo` CHECK (`precio` > 0)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `servicio_adicional` WRITE;
/*!40000 ALTER TABLE `servicio_adicional` DISABLE KEYS */;
INSERT INTO `servicio_adicional` VALUES
(1,'Tinaja caliente','',15000,'POR_RESERVA',NULL,1,'2026-12-16 19:01:02.718926','2026-12-16 19:01:02.718938',1),
(2,'Desayuno campestre','',5000,'POR_PERSONA_NOCHE',NULL,1,'2026-12-16 19:01:02.719276','2026-12-16 19:01:02.719285',1),
(3,'Arriendo de equipo GoPro','',8000,'POR_UNIDAD',3,1,'2026-12-16 19:01:02.811393','2026-12-16 19:01:02.811403',2);
/*!40000 ALTER TABLE `servicio_adicional` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `solicitud_afiliacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `solicitud_afiliacion` (
  `id_solicitud` int(11) NOT NULL AUTO_INCREMENT,
  `situacion_tributaria` varchar(12) NOT NULL,
  `tipo_persona` varchar(10) NOT NULL,
  `rut_solicitante` varchar(12) NOT NULL,
  `nombre_responsable` varchar(100) NOT NULL,
  `nombre_emprendimiento` varchar(120) NOT NULL,
  `telefono_privado` varchar(20) NOT NULL,
  `whatsapp` varchar(20) DEFAULT NULL,
  `email_contacto` varchar(150) NOT NULL,
  `direccion_exacta` varchar(200) NOT NULL,
  `registro_sernatur` varchar(30) DEFAULT NULL,
  `descripcion_propuesta` longtext DEFAULT NULL,
  `acepta_terminos` tinyint(1) NOT NULL,
  `acepta_compromiso_calidad` tinyint(1) NOT NULL,
  `estado` varchar(12) NOT NULL,
  `modalidad_aprobada` varchar(10) DEFAULT NULL,
  `motivo_resolucion` longtext DEFAULT NULL,
  `campos_observados` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`campos_observados`)),
  `fecha_postulacion` datetime(6) NOT NULL,
  `fecha_resolucion` datetime(6) DEFAULT NULL,
  `id_admin_revisor` int(11) DEFAULT NULL,
  `id_categoria` int(11) NOT NULL,
  `id_comuna` int(11) NOT NULL,
  `id_plan` int(11) NOT NULL,
  PRIMARY KEY (`id_solicitud`),
  KEY `idx_solicitud_estado_fecha` (`estado`,`fecha_postulacion`),
  KEY `solicitud_afiliacion_id_admin_revisor_7b283ad8_fk_usuario_i` (`id_admin_revisor`),
  KEY `solicitud_afiliacion_id_categoria_c6f24355_fk_categoria` (`id_categoria`),
  KEY `solicitud_afiliacion_id_comuna_d4b5921f_fk_comuna_id_comuna` (`id_comuna`),
  KEY `solicitud_afiliacion_id_plan_b0dd54b9_fk_plan_id_plan` (`id_plan`),
  CONSTRAINT `solicitud_afiliacion_id_admin_revisor_7b283ad8_fk_usuario_i` FOREIGN KEY (`id_admin_revisor`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `solicitud_afiliacion_id_categoria_c6f24355_fk_categoria` FOREIGN KEY (`id_categoria`) REFERENCES `categoria` (`id_categoria`),
  CONSTRAINT `solicitud_afiliacion_id_comuna_d4b5921f_fk_comuna_id_comuna` FOREIGN KEY (`id_comuna`) REFERENCES `comuna` (`id_comuna`),
  CONSTRAINT `solicitud_afiliacion_id_plan_b0dd54b9_fk_plan_id_plan` FOREIGN KEY (`id_plan`) REFERENCES `plan` (`id_plan`),
  CONSTRAINT `chk_solicitud_situacion` CHECK (`situacion_tributaria` in ('CON_INICIO','SIN_INICIO','EN_TRAMITE')),
  CONSTRAINT `chk_solicitud_tipo_persona` CHECK (`tipo_persona` in ('NATURAL','EMPRESA')),
  CONSTRAINT `chk_solicitud_estado` CHECK (`estado` in ('PENDIENTE','OBSERVADA','REENVIADA','APROBADA','RECHAZADA')),
  CONSTRAINT `chk_solicitud_modalidad` CHECK (`modalidad_aprobada` is null or `modalidad_aprobada` in ('FORMAL','INFORMAL')),
  CONSTRAINT `chk_solicitud_formal_con_inicio` CHECK (`modalidad_aprobada` <> 'FORMAL' or `modalidad_aprobada` is null or `situacion_tributaria` = 'CON_INICIO'),
  CONSTRAINT `chk_solicitud_acepta_condiciones` CHECK (`acepta_terminos` = 0x01 and `acepta_compromiso_calidad` = 0x01)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `solicitud_afiliacion` WRITE;
/*!40000 ALTER TABLE `solicitud_afiliacion` DISABLE KEYS */;
INSERT INTO `solicitud_afiliacion` VALUES
(1,'CON_INICIO','NATURAL','20000000-5','Rosa Fuentealba','Cabañas Bosque Nativo','+56 9 1234 5678',NULL,'cabanas@demo.biotour.cl','Camino a Tanahuillín km 4,5',NULL,'Complejo de cabañas rodeado de bosque nativo, a pasos del río.',1,1,'APROBADA','FORMAL',NULL,'[]','2026-12-16 19:01:02.708234','2026-12-16 19:01:02.705956',1,1,15,1),
(2,'CON_INICIO','NATURAL','20000001-3','Diego Muñoz','Canopy Valle de Antuco','+56 9 1234 5678',NULL,'canopy@demo.biotour.cl','Ruta Q-45 km 82',NULL,'Circuitos de canopy sobre el bosque con vista al volcán Antuco.',1,1,'APROBADA','FORMAL',NULL,'[]','2026-12-16 19:01:02.805336','2026-12-16 19:01:02.803322',1,6,1,1),
(3,'CON_INICIO','NATURAL','20000002-1','Pedro Sandoval','Camping Ribera del Biobío','+56 9 1234 5678',NULL,'camping@demo.biotour.cl','Camino Santa Bárbara–Quilaco km 3',NULL,'Sitios de camping a orillas del río Biobío, con baños y quinchos.',1,1,'APROBADA','FORMAL',NULL,'[]','2026-12-16 19:01:02.879746','2026-12-16 19:01:02.878416',1,1,3,1),
(4,'CON_INICIO','NATURAL','20000003-K','Marcela Contreras','Refugio Volcán Antuco','+56 9 1234 5678',NULL,'refugio@demo.biotour.cl','Ruta Q-45 km 90',NULL,'Cabañas al pie del volcán Antuco, cerca de la laguna del Laja.',1,1,'APROBADA','FORMAL',NULL,'[]','2026-12-16 19:01:02.961352','2026-12-16 19:01:02.959946',1,1,1,1),
(5,'CON_INICIO','NATURAL','20000004-8','Patricio Salamanca','Hostal Las Araucarias','+56 9 1234 5678',NULL,'hostal@demo.biotour.cl','Calle Rosas 450',NULL,'Hostal familiar con 6 habitaciones y desayuno casero, a pasos del río Biobío.',1,1,'APROBADA','FORMAL',NULL,'[]','2026-12-16 19:01:03.033592','2026-12-16 19:01:03.031093',1,1,3,1),
(6,'SIN_INICIO','NATURAL','20000005-6','Luis Pezo','Cabalgatas Los Robles','+56 9 1234 5678','+56 9 8123 4567','cabalgatas@demo.biotour.cl','Camino al volcán km 5',NULL,'Cabalgatas guiadas por senderos del valle de Antuco, con vista al volcán.',1,1,'APROBADA','INFORMAL',NULL,'[]','2026-12-16 19:01:03.534827','2026-12-16 19:01:03.532859',1,6,1,3),
(7,'CON_INICIO','NATURAL','12.345.678-5','Elena Curriao','Cocina del Queuco','+56 9 7654 3210','+56 9 7654 3210','postulante@demo.biotour.cl','Ruta Q-689 km 12',NULL,'Cocina tradicional pehuenche con productos de la zona.',1,1,'PENDIENTE',NULL,NULL,'[]','2026-12-16 19:01:03.544070',NULL,NULL,2,2,1);
/*!40000 ALTER TABLE `solicitud_afiliacion` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `solicitud_cambio`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `solicitud_cambio` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `tipo` varchar(20) NOT NULL,
  `datos_actuales` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`datos_actuales`)),
  `datos_nuevos` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`datos_nuevos`)),
  `comentario_emprendedor` longtext NOT NULL,
  `estado` varchar(10) NOT NULL,
  `comentario_admin` longtext NOT NULL,
  `creado_en` datetime(6) NOT NULL,
  `revisado_en` datetime(6) DEFAULT NULL,
  `emprendedor_id` int(11) NOT NULL,
  `emprendimiento_id` int(11) DEFAULT NULL,
  `modalidad_id` bigint(20) DEFAULT NULL,
  `revisado_por_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `solicitud_cambio_emprendimiento_id_c5dce2c9_fk_emprendim` (`emprendimiento_id`),
  KEY `solicitud_cambio_modalidad_id_58aca874_fk_modalidad_id` (`modalidad_id`),
  KEY `solicitud_cambio_revisado_por_id_173c0011_fk_usuario_id_usuario` (`revisado_por_id`),
  KEY `cambio_estado_idx` (`estado`,`creado_en` DESC),
  KEY `cambio_emprendedor_idx` (`emprendedor_id`,`tipo`,`estado`),
  CONSTRAINT `solicitud_cambio_emprendedor_id_08bd7b6c_fk_usuario_id_usuario` FOREIGN KEY (`emprendedor_id`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `solicitud_cambio_emprendimiento_id_c5dce2c9_fk_emprendim` FOREIGN KEY (`emprendimiento_id`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `solicitud_cambio_modalidad_id_58aca874_fk_modalidad_id` FOREIGN KEY (`modalidad_id`) REFERENCES `modalidad` (`id`),
  CONSTRAINT `solicitud_cambio_revisado_por_id_173c0011_fk_usuario_id_usuario` FOREIGN KEY (`revisado_por_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `solicitud_cambio` WRITE;
/*!40000 ALTER TABLE `solicitud_cambio` DISABLE KEYS */;
/*!40000 ALTER TABLE `solicitud_cambio` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `suscripcion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `suscripcion` (
  `id_suscripcion` int(11) NOT NULL AUTO_INCREMENT,
  `precio_acordado` int(10) unsigned DEFAULT NULL CHECK (`precio_acordado` >= 0),
  `estado` varchar(12) NOT NULL,
  `fecha_inicio_prueba` date NOT NULL,
  `fecha_fin_prueba` date NOT NULL,
  `fecha_activacion` date DEFAULT NULL,
  `proximo_vencimiento` date DEFAULT NULL,
  `id_suscripcion_pasarela` varchar(60) DEFAULT NULL,
  `fecha_baja` date DEFAULT NULL,
  `motivo_baja` varchar(60) DEFAULT NULL,
  `id_admin_baja` int(11) DEFAULT NULL,
  `id_emprendimiento` int(11) NOT NULL,
  `id_plan` int(11) NOT NULL,
  `cancelacion_solicitada_en` datetime(6) DEFAULT NULL,
  `renovacion_automatica` tinyint(1) NOT NULL,
  PRIMARY KEY (`id_suscripcion`),
  UNIQUE KEY `id_emprendimiento` (`id_emprendimiento`),
  KEY `idx_suscripcion_estado_venc` (`estado`,`proximo_vencimiento`),
  KEY `suscripcion_id_admin_baja_88bd58d9_fk_usuario_id_usuario` (`id_admin_baja`),
  KEY `suscripcion_id_plan_f2896d17_fk_plan_id_plan` (`id_plan`),
  CONSTRAINT `suscripcion_id_admin_baja_88bd58d9_fk_usuario_id_usuario` FOREIGN KEY (`id_admin_baja`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `suscripcion_id_emprendimiento_2484d41b_fk_emprendim` FOREIGN KEY (`id_emprendimiento`) REFERENCES `emprendimiento` (`id_emprendimiento`),
  CONSTRAINT `suscripcion_id_plan_f2896d17_fk_plan_id_plan` FOREIGN KEY (`id_plan`) REFERENCES `plan` (`id_plan`),
  CONSTRAINT `chk_suscripcion_estado` CHECK (`estado` in ('EN_PRUEBA','ACTIVA','VENCIDA','OCULTA','CANCELADA')),
  CONSTRAINT `chk_suscripcion_prueba` CHECK (`fecha_fin_prueba` >= `fecha_inicio_prueba`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `suscripcion` WRITE;
/*!40000 ALTER TABLE `suscripcion` DISABLE KEYS */;
INSERT INTO `suscripcion` VALUES
(1,NULL,'ACTIVA','2026-11-11','2026-11-26','2026-11-26','2026-12-26',NULL,NULL,NULL,NULL,1,2,NULL,1),
(2,NULL,'ACTIVA','2026-11-11','2026-11-26','2026-11-26','2026-12-26',NULL,NULL,NULL,NULL,2,1,NULL,1),
(3,NULL,'ACTIVA','2026-11-11','2026-11-26','2026-11-26','2026-12-26',NULL,NULL,NULL,NULL,3,1,NULL,1),
(4,NULL,'ACTIVA','2026-11-11','2026-11-26','2026-11-26','2026-12-26',NULL,NULL,NULL,NULL,4,1,NULL,1),
(5,NULL,'EN_PRUEBA','2026-12-16','2026-12-31',NULL,NULL,NULL,NULL,NULL,NULL,5,1,NULL,1),
(6,NULL,'EN_PRUEBA','2026-12-16','2026-12-31',NULL,NULL,NULL,NULL,NULL,NULL,6,3,NULL,1);
/*!40000 ALTER TABLE `suscripcion` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `token_blacklist_blacklistedtoken`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `token_blacklist_blacklistedtoken` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `blacklisted_at` datetime(6) NOT NULL,
  `token_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `token_id` (`token_id`),
  CONSTRAINT `token_blacklist_blacklistedtoken_token_id_3cc7fe56_fk` FOREIGN KEY (`token_id`) REFERENCES `token_blacklist_outstandingtoken` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `token_blacklist_blacklistedtoken` WRITE;
/*!40000 ALTER TABLE `token_blacklist_blacklistedtoken` DISABLE KEYS */;
/*!40000 ALTER TABLE `token_blacklist_blacklistedtoken` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `token_blacklist_outstandingtoken`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `token_blacklist_outstandingtoken` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `token` longtext NOT NULL,
  `created_at` datetime(6) DEFAULT NULL,
  `expires_at` datetime(6) NOT NULL,
  `user_id` int(11) DEFAULT NULL,
  `jti` varchar(255) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `token_blacklist_outstandingtoken_jti_hex_d9bdf6f7_uniq` (`jti`),
  KEY `token_blacklist_outs_user_id_83bc629a_fk_usuario_i` (`user_id`),
  CONSTRAINT `token_blacklist_outs_user_id_83bc629a_fk_usuario_i` FOREIGN KEY (`user_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `token_blacklist_outstandingtoken` WRITE;
/*!40000 ALTER TABLE `token_blacklist_outstandingtoken` DISABLE KEYS */;
/*!40000 ALTER TABLE `token_blacklist_outstandingtoken` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `tramo_cancelacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `tramo_cancelacion` (
  `id_tramo` int(11) NOT NULL AUTO_INCREMENT,
  `horas_antes` int(10) unsigned NOT NULL CHECK (`horas_antes` >= 0),
  `porcentaje_reembolso` smallint(5) unsigned NOT NULL CHECK (`porcentaje_reembolso` >= 0),
  `id_politica` int(11) NOT NULL,
  PRIMARY KEY (`id_tramo`),
  UNIQUE KEY `uq_tramo_politica_horas` (`id_politica`,`horas_antes`),
  CONSTRAINT `tramo_cancelacion_id_politica_b3fdae35_fk_politica_` FOREIGN KEY (`id_politica`) REFERENCES `politica_cancelacion` (`id_politica`),
  CONSTRAINT `chk_tramo_porcentaje` CHECK (`porcentaje_reembolso` >= 0 and `porcentaje_reembolso` <= 100)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `tramo_cancelacion` WRITE;
/*!40000 ALTER TABLE `tramo_cancelacion` DISABLE KEYS */;
INSERT INTO `tramo_cancelacion` VALUES
(1,24,100,1),
(2,0,0,1),
(3,120,100,2),
(4,24,50,2),
(5,0,0,2),
(6,336,100,3),
(7,168,50,3),
(8,0,0,3);
/*!40000 ALTER TABLE `tramo_cancelacion` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `usuario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario` (
  `last_login` datetime(6) DEFAULT NULL,
  `id_usuario` int(11) NOT NULL AUTO_INCREMENT,
  `password_hash` varchar(255) NOT NULL,
  `nombre` varchar(150) NOT NULL,
  `email` varchar(150) NOT NULL,
  `google_id` varchar(100) DEFAULT NULL,
  `rol` varchar(15) NOT NULL,
  `correo_verificado` tinyint(1) NOT NULL,
  `idioma_preferido` varchar(2) NOT NULL,
  `acepta_terminos` tinyint(1) NOT NULL,
  `fecha_aceptacion_terminos` datetime(6) DEFAULT NULL,
  `bloqueado` tinyint(1) NOT NULL,
  `motivo_bloqueo` varchar(200) DEFAULT NULL,
  `activo` tinyint(1) NOT NULL,
  `fecha_creacion` datetime(6) NOT NULL,
  `bloqueado_en` datetime(6) DEFAULT NULL,
  `debe_cambiar_password` tinyint(1) NOT NULL,
  `declara_mayor_edad` tinyint(1) NOT NULL,
  `eliminado_en` datetime(6) DEFAULT NULL,
  `privacidad_aceptada_en` datetime(6) DEFAULT NULL,
  `telefono` varchar(20) NOT NULL,
  `terminos_version` varchar(10) NOT NULL,
  `ultimo_acceso` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id_usuario`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `google_id` (`google_id`),
  KEY `usuario_rol_7df0c658` (`rol`),
  CONSTRAINT `chk_usuario_rol` CHECK (`rol` in ('ADMINISTRADOR','EMPRENDEDOR','VIAJERO')),
  CONSTRAINT `chk_usuario_idioma` CHECK (`idioma_preferido` in ('es','en','pt'))
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `usuario` WRITE;
/*!40000 ALTER TABLE `usuario` DISABLE KEYS */;
INSERT INTO `usuario` VALUES
(NULL,1,'!8d8c4fe8804ec1f6e7f0cb7478390dc8','Administración BioTour','admin@demo.biotour.cl',NULL,'ADMINISTRADOR',1,'es',1,'2026-12-16 19:01:02.393156',0,NULL,1,'2026-12-16 19:01:02.393201',NULL,0,1,NULL,'2026-12-16 19:01:02.393156','','1.0',NULL),
(NULL,2,'!03261490bbea0e45e250810f46e928b9','Alex Valdés','alex@demo.biotour.cl',NULL,'VIAJERO',1,'es',1,'2026-12-16 19:01:02.513688',0,NULL,1,'2026-12-16 19:01:02.513740',NULL,0,1,NULL,'2026-12-16 19:01:02.513688','+56911111111','1.0',NULL),
(NULL,3,'!91a152abb49527276a6bf75aec13608a','Camila Rojas','camila@demo.biotour.cl',NULL,'VIAJERO',1,'es',1,'2026-12-16 19:01:02.577290',0,NULL,1,'2026-12-16 19:01:02.577339',NULL,0,1,NULL,'2026-12-16 19:01:02.577290','','1.0',NULL),
(NULL,4,'!d558c9360fd373f7255752170123a6d0','Rosa Fuentealba','cabanas@demo.biotour.cl',NULL,'EMPRENDEDOR',1,'es',1,'2026-12-16 19:01:02.641399',0,NULL,1,'2026-12-16 19:01:02.641471',NULL,0,1,NULL,'2026-12-16 19:01:02.641399','','1.0',NULL),
(NULL,5,'!56dd980aa5381d35f0c96f313904db67','Diego Muñoz','canopy@demo.biotour.cl',NULL,'EMPRENDEDOR',1,'es',1,'2026-12-16 19:01:02.738184',0,NULL,1,'2026-12-16 19:01:02.738238',NULL,0,1,NULL,'2026-12-16 19:01:02.738184','','1.0',NULL),
(NULL,6,'!a7107bc1137b6d27244bb1b563d057c4','Pedro Sandoval','camping@demo.biotour.cl',NULL,'EMPRENDEDOR',1,'es',1,'2026-12-16 19:01:02.816597',0,NULL,1,'2026-12-16 19:01:02.816651',NULL,0,1,NULL,'2026-12-16 19:01:02.816597','','1.0',NULL),
(NULL,7,'!0f3b1563af7eea5c47d095ad6939255d','Marcela Contreras','refugio@demo.biotour.cl',NULL,'EMPRENDEDOR',1,'es',1,'2026-12-16 19:01:02.890216',0,NULL,1,'2026-12-16 19:01:02.890285',NULL,0,1,NULL,'2026-12-16 19:01:02.890216','','1.0',NULL),
(NULL,8,'!c653af7629e9c0ca75bfc932dd126cfb','Patricio Salamanca','hostal@demo.biotour.cl',NULL,'EMPRENDEDOR',1,'es',1,'2026-12-16 19:01:02.966883',0,NULL,1,'2026-12-16 19:01:02.966928',NULL,0,1,NULL,'2026-12-16 19:01:02.966883','','1.0',NULL),
(NULL,9,'!2cc73a6c2e187b26ccb80ccbb0985896','Jorge Muñoz','jorge@demo.biotour.cl',NULL,'VIAJERO',1,'es',1,'2026-12-16 19:01:03.098315',0,NULL,1,'2026-12-16 19:01:03.098356',NULL,0,1,NULL,'2026-12-16 19:01:03.098315','','1.0',NULL),
(NULL,10,'!b10cf5cad51e1703c2bb4600a47a86ce','Valentina Soto','valentina@demo.biotour.cl',NULL,'VIAJERO',1,'es',1,'2026-12-16 19:01:03.165276',0,NULL,1,'2026-12-16 19:01:03.165361',NULL,0,1,NULL,'2026-12-16 19:01:03.165276','','1.0',NULL),
(NULL,11,'!2669282143b826b9480f0341f2639204','Matías Pérez','matias@demo.biotour.cl',NULL,'VIAJERO',1,'es',1,'2026-12-16 19:01:03.227888',0,NULL,1,'2026-12-16 19:01:03.227968',NULL,0,1,NULL,'2026-12-16 19:01:03.227888','','1.0',NULL),
(NULL,12,'!8f0274e1c44cf01e870ccbaa8ed8f317','Daniela Rojas','daniela@demo.biotour.cl',NULL,'VIAJERO',1,'es',1,'2026-12-16 19:01:03.294074',0,NULL,1,'2026-12-16 19:01:03.294156',NULL,0,1,NULL,'2026-12-16 19:01:03.294074','','1.0',NULL),
(NULL,13,'!28644f901debe0c865dec4dd446a577c','Tomás Vera','tomas@demo.biotour.cl',NULL,'VIAJERO',1,'es',1,'2026-12-16 19:01:03.355528',0,NULL,1,'2026-12-16 19:01:03.355616',NULL,0,1,NULL,'2026-12-16 19:01:03.355528','','1.0',NULL),
(NULL,14,'!b3682df374af291d8352b73a44348c91','Luis Pezo','cabalgatas@demo.biotour.cl',NULL,'EMPRENDEDOR',1,'es',1,'2026-12-16 19:01:03.467312',0,NULL,1,'2026-12-16 19:01:03.467345',NULL,0,1,NULL,'2026-12-16 19:01:03.467312','','1.0',NULL);
/*!40000 ALTER TABLE `usuario` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

