-- MariaDB dump 10.19  Distrib 10.4.32-MariaDB, for Win64 (AMD64)
--
-- Host: 127.0.0.1    Database: ojt_manager
-- ------------------------------------------------------
-- Server version	10.11.19-MariaDB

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

--
-- Table structure for table `app_dailylog`
--

DROP TABLE IF EXISTS `app_dailylog`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `app_dailylog` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `work_date` date NOT NULL,
  `clock_in` datetime(6) NOT NULL,
  `clock_out` datetime(6) NOT NULL,
  `hours_rendered` decimal(5,2) NOT NULL,
  `tasks` longtext NOT NULL,
  `status` varchar(10) NOT NULL,
  `remarks` longtext NOT NULL,
  `reviewed_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `reviewed_by_id` bigint(20) DEFAULT NULL,
  `student_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uniq_log_per_student_per_day` (`student_id`,`work_date`),
  KEY `app_dailylo_student_a20510_idx` (`student_id`,`status`),
  KEY `app_dailylo_student_f2327c_idx` (`student_id`,`work_date`),
  KEY `app_dailylo_status_4998d9_idx` (`status`),
  KEY `app_dailylog_reviewed_by_id_ec43d267_fk_app_user_id` (`reviewed_by_id`),
  CONSTRAINT `app_dailylog_reviewed_by_id_ec43d267_fk_app_user_id` FOREIGN KEY (`reviewed_by_id`) REFERENCES `app_user` (`id`),
  CONSTRAINT `app_dailylog_student_id_44f03103_fk_app_studentprofile_user_id` FOREIGN KEY (`student_id`) REFERENCES `app_studentprofile` (`user_id`),
  CONSTRAINT `log_clock_out_after_clock_in` CHECK (`clock_out` > `clock_in`)
) ENGINE=InnoDB AUTO_INCREMENT=190 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `app_dailylog`
--

/*!40000 ALTER TABLE `app_dailylog` DISABLE KEYS */;
INSERT INTO `app_dailylog` (`id`, `work_date`, `clock_in`, `clock_out`, `hours_rendered`, `tasks`, `status`, `remarks`, `reviewed_at`, `created_at`, `updated_at`, `reviewed_by_id`, `student_id`) VALUES (121,'2026-11-02','2026-11-02 00:00:00.000000','2026-11-02 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','APPROVED','Verified against mentor endorsement.','2026-11-04 10:03:52.972466','2026-12-07 09:56:03.161135','2026-12-07 10:03:52.976261',9,11),(122,'2026-11-03','2026-11-03 00:00:00.000000','2026-11-03 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','APPROVED','Verified against mentor endorsement.','2026-11-05 10:03:52.977999','2026-12-07 09:56:03.165827','2026-12-07 10:03:52.980066',9,11),(123,'2026-11-04','2026-11-04 00:00:00.000000','2026-11-04 08:30:00.000000',8.50,'Assisted the data team in cleaning weekly operational reports.','APPROVED','Verified against mentor endorsement.','2026-11-06 10:03:52.981580','2026-12-07 09:56:03.169319','2026-12-07 10:03:52.985210',9,11),(124,'2026-11-05','2026-11-05 00:00:00.000000','2026-11-05 08:30:00.000000',8.50,'Implemented client-side form validation and accessibility fixes.','APPROVED','Verified against mentor endorsement.','2026-11-07 10:03:52.986776','2026-12-07 09:56:03.175903','2026-12-07 10:03:52.989470',9,11),(125,'2026-11-06','2026-11-06 00:00:00.000000','2026-11-06 08:30:00.000000',8.50,'Participated in daily stand-up and updated the task board.','APPROVED','Verified against mentor endorsement.','2026-11-08 10:03:52.990994','2026-12-07 09:56:03.178413','2026-12-07 10:03:52.992699',9,11),(126,'2026-11-09','2026-11-09 00:00:00.000000','2026-11-09 08:30:00.000000',8.50,'Prepared database backup and verified restore procedures.','APPROVED','Verified against mentor endorsement.','2026-11-11 10:03:52.994859','2026-12-07 09:56:03.181417','2026-12-07 10:03:52.996848',9,11),(127,'2026-11-10','2026-11-10 00:00:00.000000','2026-11-10 08:30:00.000000',8.50,'Drafted technical documentation for the onboarding module.','APPROVED','Verified against mentor endorsement.','2026-11-12 10:03:52.999367','2026-12-07 09:56:03.185005','2026-12-07 10:03:53.001262',9,11),(128,'2026-11-11','2026-11-11 00:00:00.000000','2026-11-11 08:30:00.000000',8.50,'Migrated UI wireframes into responsive Bootstrap components.','APPROVED','Verified against mentor endorsement.','2026-11-13 10:03:53.003367','2026-12-07 09:56:03.188513','2026-12-07 10:03:53.005919',9,11),(129,'2026-11-12','2026-11-12 00:00:00.000000','2026-11-12 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','APPROVED','Verified against mentor endorsement.','2026-11-14 10:03:53.007962','2026-12-07 09:56:03.191514','2026-12-07 10:03:53.010987',9,11),(130,'2026-11-13','2026-11-13 00:00:00.000000','2026-11-13 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','APPROVED','Verified against mentor endorsement.','2026-11-15 10:03:53.012586','2026-12-07 09:56:03.193605','2026-12-07 10:03:53.015791',9,11),(131,'2026-11-16','2026-11-16 00:00:00.000000','2026-11-16 08:30:00.000000',8.50,'Assisted the data team in cleaning weekly operational reports.','APPROVED','Verified against mentor endorsement.','2026-11-18 10:03:53.016356','2026-12-07 09:56:03.196615','2026-12-07 10:03:53.019986',9,11),(132,'2026-11-17','2026-11-17 00:00:00.000000','2026-11-17 08:30:00.000000',8.50,'Implemented client-side form validation and accessibility fixes.','APPROVED','Verified against mentor endorsement.','2026-11-19 10:03:53.020983','2026-12-07 09:56:03.201136','2026-12-07 10:03:53.022619',9,11),(133,'2026-11-18','2026-11-18 00:00:00.000000','2026-11-18 08:30:00.000000',8.50,'Participated in daily stand-up and updated the task board.','APPROVED','Verified against mentor endorsement.','2026-11-20 10:03:53.025320','2026-12-07 09:56:03.204136','2026-12-07 10:03:53.027278',9,11),(134,'2026-11-19','2026-11-19 00:00:00.000000','2026-11-19 08:30:00.000000',8.50,'Prepared database backup and verified restore procedures.','APPROVED','Verified against mentor endorsement.','2026-11-21 10:03:53.028860','2026-12-07 09:56:03.208170','2026-12-07 10:03:53.031462',9,11),(135,'2026-11-20','2026-11-20 00:00:00.000000','2026-11-20 08:30:00.000000',8.50,'Drafted technical documentation for the onboarding module.','APPROVED','Verified against mentor endorsement.','2026-11-22 10:03:53.033162','2026-12-07 09:56:03.211377','2026-12-07 10:03:53.035813',9,11),(136,'2026-11-23','2026-11-23 00:00:00.000000','2026-11-23 08:30:00.000000',8.50,'Migrated UI wireframes into responsive Bootstrap components.','APPROVED','Verified against mentor endorsement.','2026-11-25 10:03:53.036760','2026-12-07 09:56:03.237851','2026-12-07 10:03:53.039390',9,11),(137,'2026-11-24','2026-11-24 00:00:00.000000','2026-11-24 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','APPROVED','Verified against mentor endorsement.','2026-11-26 10:03:53.040427','2026-12-07 09:56:03.240440','2026-12-07 10:03:53.043388',9,11),(138,'2026-11-25','2026-11-25 00:00:00.000000','2026-11-25 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','APPROVED','Verified against mentor endorsement.','2026-11-27 10:03:53.044383','2026-12-07 09:56:03.244127','2026-12-07 10:03:53.045852',9,11),(139,'2026-11-26','2026-11-26 00:00:00.000000','2026-11-26 08:30:00.000000',8.50,'Assisted the data team in cleaning weekly operational reports.','APPROVED','Verified against mentor endorsement.','2026-11-28 10:03:53.046865','2026-12-07 09:56:03.247781','2026-12-07 10:03:53.066480',9,11),(140,'2026-11-27','2026-11-27 00:00:00.000000','2026-11-27 08:30:00.000000',8.50,'Implemented client-side form validation and accessibility fixes.','APPROVED','Verified against mentor endorsement.','2026-11-29 10:03:53.068111','2026-12-07 09:56:03.250851','2026-12-07 10:03:53.071475',9,11),(141,'2026-11-30','2026-11-30 00:00:00.000000','2026-11-30 08:30:00.000000',8.50,'Participated in daily stand-up and updated the task board.','APPROVED','Verified against mentor endorsement.','2026-12-02 10:03:53.073992','2026-12-07 09:56:03.254463','2026-12-07 10:03:53.075003',9,11),(142,'2026-12-01','2026-12-01 00:00:00.000000','2026-12-01 08:30:00.000000',8.50,'Prepared database backup and verified restore procedures.','APPROVED','Verified against mentor endorsement.','2026-12-03 10:03:53.077097','2026-12-07 09:56:03.258205','2026-12-07 10:03:53.078724',9,11),(143,'2026-12-02','2026-12-02 00:00:00.000000','2026-12-02 08:30:00.000000',8.50,'Drafted technical documentation for the onboarding module.','APPROVED','Verified against mentor endorsement.','2026-12-04 10:03:53.080725','2026-12-07 09:56:03.260435','2026-12-07 10:03:53.080725',9,11),(144,'2026-12-03','2026-12-03 00:00:00.000000','2026-12-03 08:30:00.000000',8.50,'Migrated UI wireframes into responsive Bootstrap components.','APPROVED','Verified against mentor endorsement.','2026-12-05 10:03:53.084102','2026-12-07 09:56:03.264266','2026-12-07 10:03:53.086140',9,11),(145,'2026-12-04','2026-12-04 00:00:00.000000','2026-12-04 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','PENDING','',NULL,'2026-12-07 09:56:03.266887','2026-12-07 10:03:53.089127',NULL,11),(146,'2026-12-07','2026-12-07 00:00:00.000000','2026-12-07 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','PENDING','',NULL,'2026-12-07 09:56:03.270239','2026-12-07 10:03:53.092176',NULL,11),(147,'2026-11-09','2026-11-09 00:00:00.000000','2026-11-09 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','APPROVED','Verified against mentor endorsement.','2026-11-11 10:03:53.094143','2026-12-07 09:56:03.271791','2026-12-07 10:03:53.096165',9,12),(148,'2026-11-10','2026-11-10 00:00:00.000000','2026-11-10 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','APPROVED','Verified against mentor endorsement.','2026-11-12 10:03:53.097215','2026-12-07 09:56:03.275450','2026-12-07 10:03:53.099741',9,12),(149,'2026-11-11','2026-11-11 00:00:00.000000','2026-11-11 08:30:00.000000',8.50,'Assisted the data team in cleaning weekly operational reports.','APPROVED','Verified against mentor endorsement.','2026-11-13 10:03:53.100663','2026-12-07 09:56:03.280070','2026-12-07 10:03:53.103266',9,12),(150,'2026-11-12','2026-11-12 00:00:00.000000','2026-11-12 08:30:00.000000',8.50,'Implemented client-side form validation and accessibility fixes.','APPROVED','Verified against mentor endorsement.','2026-11-14 10:03:53.104314','2026-12-07 09:56:03.284235','2026-12-07 10:03:53.105880',9,12),(151,'2026-11-13','2026-11-13 00:00:00.000000','2026-11-13 08:30:00.000000',8.50,'Participated in daily stand-up and updated the task board.','APPROVED','Verified against mentor endorsement.','2026-11-15 10:03:53.106943','2026-12-07 09:56:03.287731','2026-12-07 10:03:53.108490',9,12),(152,'2026-11-16','2026-11-16 00:00:00.000000','2026-11-16 08:30:00.000000',8.50,'Prepared database backup and verified restore procedures.','APPROVED','Verified against mentor endorsement.','2026-11-18 10:03:53.109547','2026-12-07 09:56:03.291701','2026-12-07 10:03:53.110566',9,12),(153,'2026-11-17','2026-11-17 00:00:00.000000','2026-11-17 08:30:00.000000',8.50,'Drafted technical documentation for the onboarding module.','APPROVED','Verified against mentor endorsement.','2026-11-19 10:03:53.112831','2026-12-07 09:56:03.294378','2026-12-07 10:03:53.114542',9,12),(154,'2026-11-18','2026-11-18 00:00:00.000000','2026-11-18 08:30:00.000000',8.50,'Migrated UI wireframes into responsive Bootstrap components.','APPROVED','Verified against mentor endorsement.','2026-11-20 10:03:53.115605','2026-12-07 09:56:03.296336','2026-12-07 10:03:53.116554',9,12),(155,'2026-11-19','2026-11-19 00:00:00.000000','2026-11-19 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','APPROVED','Verified against mentor endorsement.','2026-11-21 10:03:53.119152','2026-12-07 09:56:03.300532','2026-12-07 10:03:53.120752',9,12),(156,'2026-11-20','2026-11-20 00:00:00.000000','2026-11-20 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','APPROVED','Verified against mentor endorsement.','2026-11-22 10:03:53.120752','2026-12-07 09:56:03.303115','2026-12-07 10:03:53.123355',9,12),(157,'2026-11-23','2026-11-23 00:00:00.000000','2026-11-23 08:30:00.000000',8.50,'Assisted the data team in cleaning weekly operational reports.','APPROVED','Verified against mentor endorsement.','2026-11-25 10:03:53.124327','2026-12-07 09:56:03.306167','2026-12-07 10:03:53.126374',9,12),(158,'2026-11-24','2026-11-24 00:00:00.000000','2026-11-24 08:30:00.000000',8.50,'Implemented client-side form validation and accessibility fixes.','APPROVED','Verified against mentor endorsement.','2026-11-26 10:03:53.127889','2026-12-07 09:56:03.310341','2026-12-07 10:03:53.131079',9,12),(159,'2026-11-25','2026-11-25 00:00:00.000000','2026-11-25 08:30:00.000000',8.50,'Participated in daily stand-up and updated the task board.','REJECTED','Task narrative is too vague. Please resubmit with specifics.','2026-11-26 10:03:53.132699','2026-12-07 09:56:03.312896','2026-12-07 10:03:53.135797',9,12),(160,'2026-11-26','2026-11-26 00:00:00.000000','2026-11-26 08:30:00.000000',8.50,'Prepared database backup and verified restore procedures.','APPROVED','Verified against mentor endorsement.','2026-11-28 10:03:53.136759','2026-12-07 09:56:03.316984','2026-12-07 10:03:53.139358',9,12),(161,'2026-11-27','2026-11-27 00:00:00.000000','2026-11-27 08:30:00.000000',8.50,'Drafted technical documentation for the onboarding module.','APPROVED','Verified against mentor endorsement.','2026-11-29 10:03:53.140822','2026-12-07 09:56:03.320602','2026-12-07 10:03:53.144453',9,12),(162,'2026-11-30','2026-11-30 00:00:00.000000','2026-11-30 08:30:00.000000',8.50,'Migrated UI wireframes into responsive Bootstrap components.','APPROVED','Verified against mentor endorsement.','2026-12-02 10:03:53.146582','2026-12-07 09:56:03.324257','2026-12-07 10:03:53.149161',9,12),(163,'2026-12-01','2026-12-01 00:00:00.000000','2026-12-01 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','APPROVED','Verified against mentor endorsement.','2026-12-03 10:03:53.152388','2026-12-07 09:56:03.327722','2026-12-07 10:03:53.153440',9,12),(164,'2026-12-02','2026-12-02 00:00:00.000000','2026-12-02 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','APPROVED','Verified against mentor endorsement.','2026-12-04 10:03:53.156183','2026-12-07 09:56:03.332331','2026-12-07 10:03:53.158827',9,12),(165,'2026-12-03','2026-12-03 00:00:00.000000','2026-12-03 08:30:00.000000',8.50,'Assisted the data team in cleaning weekly operational reports.','APPROVED','Verified against mentor endorsement.','2026-12-05 10:03:53.159869','2026-12-07 09:56:03.336332','2026-12-07 10:03:53.162439',9,12),(166,'2026-12-04','2026-12-04 00:00:00.000000','2026-12-04 08:30:00.000000',8.50,'Implemented client-side form validation and accessibility fixes.','PENDING','',NULL,'2026-12-07 09:56:03.340485','2026-12-07 10:03:53.166455',NULL,12),(167,'2026-12-07','2026-12-07 00:00:00.000000','2026-12-07 08:30:00.000000',8.50,'Participated in daily stand-up and updated the task board.','PENDING','',NULL,'2026-12-07 09:56:03.344101','2026-12-07 10:03:53.170994',NULL,12),(168,'2026-11-23','2026-11-23 00:00:00.000000','2026-11-23 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','APPROVED','Verified against mentor endorsement.','2026-11-25 10:03:53.172588','2026-12-07 09:56:03.348727','2026-12-07 10:03:53.174665',10,13),(169,'2026-11-24','2026-11-24 00:00:00.000000','2026-11-24 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','APPROVED','Verified against mentor endorsement.','2026-11-26 10:03:53.177212','2026-12-07 09:56:03.351332','2026-12-07 10:03:53.179627',10,13),(170,'2026-11-25','2026-11-25 00:00:00.000000','2026-11-25 08:30:00.000000',8.50,'Assisted the data team in cleaning weekly operational reports.','APPROVED','Verified against mentor endorsement.','2026-11-27 10:03:53.180647','2026-12-07 09:56:03.355916','2026-12-07 10:03:53.184284',10,13),(171,'2026-11-26','2026-11-26 00:00:00.000000','2026-11-26 08:30:00.000000',8.50,'Implemented client-side form validation and accessibility fixes.','APPROVED','Verified against mentor endorsement.','2026-11-28 10:03:53.185288','2026-12-07 09:56:03.360441','2026-12-07 10:03:53.188338',10,13),(172,'2026-11-27','2026-11-27 00:00:00.000000','2026-11-27 08:30:00.000000',8.50,'Participated in daily stand-up and updated the task board.','APPROVED','Verified against mentor endorsement.','2026-11-29 10:03:53.189425','2026-12-07 09:56:03.365008','2026-12-07 10:03:53.192408',10,13),(173,'2026-11-30','2026-11-30 00:00:00.000000','2026-11-30 08:30:00.000000',8.50,'Prepared database backup and verified restore procedures.','APPROVED','Verified against mentor endorsement.','2026-12-02 10:03:53.193922','2026-12-07 09:56:03.369922','2026-12-07 10:03:53.196100',10,13),(174,'2026-12-01','2026-12-01 00:00:00.000000','2026-12-01 08:30:00.000000',8.50,'Drafted technical documentation for the onboarding module.','APPROVED','Verified against mentor endorsement.','2026-12-03 10:03:53.198176','2026-12-07 09:56:03.375132','2026-12-07 10:03:53.200456',10,13),(175,'2026-12-02','2026-12-02 00:00:00.000000','2026-12-02 08:30:00.000000',8.50,'Migrated UI wireframes into responsive Bootstrap components.','APPROVED','Verified against mentor endorsement.','2026-12-04 10:03:53.202470','2026-12-07 09:56:03.382096','2026-12-07 10:03:53.205051',10,13),(176,'2026-12-03','2026-12-03 00:00:00.000000','2026-12-03 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','APPROVED','Verified against mentor endorsement.','2026-12-05 10:03:53.206612','2026-12-07 09:56:03.389698','2026-12-07 10:03:53.209147',10,13),(177,'2026-12-04','2026-12-04 00:00:00.000000','2026-12-04 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','PENDING','',NULL,'2026-12-07 09:56:03.395717','2026-12-07 10:03:53.215165',NULL,13),(178,'2026-12-07','2026-12-07 00:00:00.000000','2026-12-07 08:30:00.000000',8.50,'Assisted the data team in cleaning weekly operational reports.','PENDING','',NULL,'2026-12-07 09:56:03.402115','2026-12-07 10:03:53.219531',NULL,13),(179,'2026-11-23','2026-11-23 00:00:00.000000','2026-11-23 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','APPROVED','Verified against mentor endorsement.','2026-11-25 10:03:53.221588','2026-12-07 09:56:03.408063','2026-12-07 10:03:53.227377',10,14),(180,'2026-11-24','2026-11-24 00:00:00.000000','2026-11-24 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','APPROVED','Verified against mentor endorsement.','2026-11-26 10:03:53.229967','2026-12-07 09:56:03.414247','2026-12-07 10:03:53.233558',10,14),(181,'2026-11-25','2026-11-25 00:00:00.000000','2026-11-25 08:30:00.000000',8.50,'Assisted the data team in cleaning weekly operational reports.','APPROVED','Verified against mentor endorsement.','2026-11-27 10:03:53.235108','2026-12-07 09:56:03.421227','2026-12-07 10:03:53.238153',10,14),(182,'2026-11-26','2026-11-26 00:00:00.000000','2026-11-26 08:30:00.000000',8.50,'Implemented client-side form validation and accessibility fixes.','APPROVED','Verified against mentor endorsement.','2026-11-28 10:03:53.240183','2026-12-07 09:56:03.427950','2026-12-07 10:03:53.243232',10,14),(183,'2026-11-27','2026-11-27 00:00:00.000000','2026-11-27 08:30:00.000000',8.50,'Participated in daily stand-up and updated the task board.','APPROVED','Verified against mentor endorsement.','2026-11-29 10:03:53.244252','2026-12-07 09:56:03.433545','2026-12-07 10:03:53.246787',10,14),(184,'2026-11-30','2026-11-30 00:00:00.000000','2026-11-30 08:30:00.000000',8.50,'Prepared database backup and verified restore procedures.','APPROVED','Verified against mentor endorsement.','2026-12-02 10:03:53.248340','2026-12-07 09:56:03.440931','2026-12-07 10:03:53.250871',10,14),(185,'2026-12-01','2026-12-01 00:00:00.000000','2026-12-01 08:30:00.000000',8.50,'Drafted technical documentation for the onboarding module.','APPROVED','Verified against mentor endorsement.','2026-12-03 10:03:53.253498','2026-12-07 09:56:03.448838','2026-12-07 10:03:53.256150',10,14),(186,'2026-12-02','2026-12-02 00:00:00.000000','2026-12-02 08:30:00.000000',8.50,'Migrated UI wireframes into responsive Bootstrap components.','APPROVED','Verified against mentor endorsement.','2026-12-04 10:03:53.257942','2026-12-07 09:56:03.453715','2026-12-07 10:03:53.260039',10,14),(187,'2026-12-03','2026-12-03 00:00:00.000000','2026-12-03 08:30:00.000000',8.50,'Reviewed pull requests and documented QA findings for the sprint.','APPROVED','Verified against mentor endorsement.','2026-12-05 10:03:53.261632','2026-12-07 09:56:03.458982','2026-12-07 10:03:53.264334',10,14),(188,'2026-12-04','2026-12-04 00:00:00.000000','2026-12-04 08:30:00.000000',8.50,'Tested API endpoints with Postman and logged defect tickets.','PENDING','',NULL,'2026-12-07 09:56:03.464674','2026-12-07 10:03:53.268686',NULL,14),(189,'2026-12-07','2026-12-07 00:00:00.000000','2026-12-07 08:30:00.000000',8.50,'Assisted the data team in cleaning weekly operational reports.','PENDING','',NULL,'2026-12-07 09:56:03.470297','2026-12-07 10:03:53.272384',NULL,14);
/*!40000 ALTER TABLE `app_dailylog` ENABLE KEYS */;

--
-- Table structure for table `app_studentprofile`
--

DROP TABLE IF EXISTS `app_studentprofile`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `app_studentprofile` (
  `user_id` bigint(20) NOT NULL,
  `student_number` varchar(20) NOT NULL,
  `program` varchar(120) NOT NULL,
  `company` varchar(150) NOT NULL,
  `industry_mentor` varchar(120) NOT NULL,
  `required_hours` int(10) unsigned NOT NULL CHECK (`required_hours` >= 0),
  `start_date` date NOT NULL,
  `end_date` date NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `advisor_id` bigint(20) NOT NULL,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `student_number` (`student_number`),
  KEY `app_student_advisor_b61fd7_idx` (`advisor_id`),
  KEY `app_student_start_d_ae32d7_idx` (`start_date`,`end_date`),
  CONSTRAINT `app_studentprofile_advisor_id_1b277f2d_fk_app_user_id` FOREIGN KEY (`advisor_id`) REFERENCES `app_user` (`id`),
  CONSTRAINT `app_studentprofile_user_id_2c14c630_fk_app_user_id` FOREIGN KEY (`user_id`) REFERENCES `app_user` (`id`),
  CONSTRAINT `profile_end_after_start` CHECK (`end_date` > `start_date`),
  CONSTRAINT `profile_required_hours_positive` CHECK (`required_hours` > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `app_studentprofile`
--

/*!40000 ALTER TABLE `app_studentprofile` DISABLE KEYS */;
INSERT INTO `app_studentprofile` (`user_id`, `student_number`, `program`, `company`, `industry_mentor`, `required_hours`, `start_date`, `end_date`, `created_at`, `updated_at`, `advisor_id`) VALUES (11,'2022-00123','BS Information Technology','Northwind Digital Solutions','Engr. Liza Fernandez',486,'2026-09-28','2027-03-27','2026-12-07 09:55:58.665101','2026-12-07 10:03:47.818680',9),(12,'2022-00124','BS Computer Science','Bluewave Analytics','Mr. Paolo Lim',486,'2026-09-28','2027-03-27','2026-12-07 09:56:00.126987','2026-12-07 10:03:49.449159',9),(13,'2022-00125','BS Information Systems','Summit Health Systems','Ms. Grace Uy',486,'2026-10-12','2027-04-10','2026-12-07 09:56:01.707964','2026-12-07 10:03:51.199985',10),(14,'2022-00126','BS Information Technology','PixelForge Studios','Mr. Aldrin Go',486,'2026-10-26','2027-04-24','2026-12-07 09:56:03.157971','2026-12-07 10:03:52.966452',10);
/*!40000 ALTER TABLE `app_studentprofile` ENABLE KEYS */;

--
-- Table structure for table `app_submission`
--

DROP TABLE IF EXISTS `app_submission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `app_submission` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `kind` varchar(10) NOT NULL,
  `week_number` int(10) unsigned DEFAULT NULL CHECK (`week_number` >= 0),
  `title` varchar(150) NOT NULL,
  `file` varchar(100) NOT NULL,
  `file_size` int(10) unsigned NOT NULL CHECK (`file_size` >= 0),
  `mime_type` varchar(100) NOT NULL,
  `status` varchar(10) NOT NULL,
  `score` decimal(5,2) DEFAULT NULL,
  `feedback` longtext NOT NULL,
  `submitted_at` datetime(6) NOT NULL,
  `reviewed_at` datetime(6) DEFAULT NULL,
  `reviewed_by_id` bigint(20) DEFAULT NULL,
  `student_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uniq_submission_week` (`student_id`,`kind`,`week_number`),
  KEY `app_submission_reviewed_by_id_96667212_fk_app_user_id` (`reviewed_by_id`),
  KEY `app_submiss_student_dbce9c_idx` (`student_id`,`status`),
  KEY `app_submiss_kind_065b6c_idx` (`kind`,`status`),
  KEY `app_submiss_status_8438a6_idx` (`status`),
  CONSTRAINT `app_submission_reviewed_by_id_96667212_fk_app_user_id` FOREIGN KEY (`reviewed_by_id`) REFERENCES `app_user` (`id`),
  CONSTRAINT `app_submission_student_id_375eb51e_fk_app_studentprofile_user_id` FOREIGN KEY (`student_id`) REFERENCES `app_studentprofile` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=33 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `app_submission`
--

/*!40000 ALTER TABLE `app_submission` DISABLE KEYS */;
INSERT INTO `app_submission` (`id`, `kind`, `week_number`, `title`, `file`, `file_size`, `mime_type`, `status`, `score`, `feedback`, `submitted_at`, `reviewed_at`, `reviewed_by_id`, `student_id`) VALUES (17,'WEEKLY',1,'Orientation and onboarding summary','submissions/2022-00123/2026/12/week-1-2022-00123_TG5HOZS.pdf',838,'application/pdf','APPROVED',95.00,'Well documented. Keep it up.','2026-12-07 09:56:03.475932','2026-12-07 10:03:53.276837',9,11),(18,'WEEKLY',2,'Weekly progress report - sprint 2','submissions/2022-00123/2026/12/week-2-2022-00123_1qx7N5i.pdf',837,'application/pdf','APPROVED',91.50,'Good detail on testing activities.','2026-12-07 09:56:03.486787','2026-12-07 10:03:53.280873',9,11),(19,'WEEKLY',3,'Weekly progress report - sprint 3','submissions/2022-00123/2026/12/week-3-2022-00123_momWmwN.pdf',837,'application/pdf','PENDING',NULL,'','2026-12-07 09:56:03.497940',NULL,NULL,11),(20,'MILESTONE',NULL,'Capstone proposal defense','submissions/2022-00123/2026/12/milestone-2022-00123_QlimJq0.pdf',782,'application/pdf','PENDING',NULL,'','2026-12-07 09:56:03.506546',NULL,NULL,11),(21,'WEEKLY',1,'Orientation and onboarding summary','submissions/2022-00124/2026/12/week-1-2022-00124_xgvslo2.pdf',826,'application/pdf','APPROVED',95.00,'Well documented. Keep it up.','2026-12-07 09:56:03.515206','2026-12-07 10:03:53.293725',9,12),(22,'WEEKLY',2,'Weekly progress report - sprint 2','submissions/2022-00124/2026/12/week-2-2022-00124_pysz4JX.pdf',825,'application/pdf','APPROVED',91.50,'Good detail on testing activities.','2026-12-07 09:56:03.520816','2026-12-07 10:03:53.298368',9,12),(23,'WEEKLY',3,'Weekly progress report - sprint 3','submissions/2022-00124/2026/12/week-3-2022-00124_Dy2qhZP.pdf',825,'application/pdf','PENDING',NULL,'','2026-12-07 09:56:03.528891',NULL,NULL,12),(24,'MILESTONE',NULL,'Capstone proposal defense','submissions/2022-00124/2026/12/milestone-2022-00124_Xy5vSZ8.pdf',773,'application/pdf','PENDING',NULL,'','2026-12-07 09:56:03.538671',NULL,NULL,12),(25,'WEEKLY',1,'Orientation and onboarding summary','submissions/2022-00125/2026/12/week-1-2022-00125_2qIQ7vg.pdf',830,'application/pdf','APPROVED',95.00,'Well documented. Keep it up.','2026-12-07 09:56:03.546976','2026-12-07 10:03:53.311267',10,13),(26,'WEEKLY',2,'Weekly progress report - sprint 2','submissions/2022-00125/2026/12/week-2-2022-00125_CxtBDAm.pdf',829,'application/pdf','APPROVED',91.50,'Good detail on testing activities.','2026-12-07 09:56:03.556558','2026-12-07 10:03:53.315182',10,13),(27,'WEEKLY',3,'Weekly progress report - sprint 3','submissions/2022-00125/2026/12/week-3-2022-00125_pi8bQ3R.pdf',829,'application/pdf','PENDING',NULL,'','2026-12-07 09:56:03.568106',NULL,NULL,13),(28,'MILESTONE',NULL,'Capstone proposal defense','submissions/2022-00125/2026/12/milestone-2022-00125_WuHkv4w.pdf',777,'application/pdf','PENDING',NULL,'','2026-12-07 09:56:03.583295',NULL,NULL,13),(29,'WEEKLY',1,'Orientation and onboarding summary','submissions/2022-00126/2026/12/week-1-2022-00126_5yvGPw6.pdf',825,'application/pdf','APPROVED',95.00,'Well documented. Keep it up.','2026-12-07 09:56:03.590353','2026-12-07 10:03:53.327871',10,14),(30,'WEEKLY',2,'Weekly progress report - sprint 2','submissions/2022-00126/2026/12/week-2-2022-00126_oiz4fz9.pdf',824,'application/pdf','APPROVED',91.50,'Good detail on testing activities.','2026-12-07 09:56:03.596869','2026-12-07 10:03:53.331619',10,14),(31,'WEEKLY',3,'Weekly progress report - sprint 3','submissions/2022-00126/2026/12/week-3-2022-00126_dA1EjWu.pdf',824,'application/pdf','PENDING',NULL,'','2026-12-07 09:56:03.603286',NULL,NULL,14),(32,'MILESTONE',NULL,'Capstone proposal defense','submissions/2022-00126/2026/12/milestone-2022-00126_RafXBtw.pdf',778,'application/pdf','PENDING',NULL,'','2026-12-07 09:56:03.609823',NULL,NULL,14);
/*!40000 ALTER TABLE `app_submission` ENABLE KEYS */;

--
-- Table structure for table `app_user`
--

DROP TABLE IF EXISTS `app_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `app_user` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `email` varchar(254) NOT NULL,
  `role` varchar(10) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `app_user`
--

/*!40000 ALTER TABLE `app_user` DISABLE KEYS */;
INSERT INTO `app_user` (`id`, `password`, `last_login`, `is_superuser`, `username`, `first_name`, `last_name`, `is_staff`, `is_active`, `date_joined`, `email`, `role`) VALUES (8,'pbkdf2_sha256$1500000$DJlbLB5ShceLAlHt2URqDr$YUIYhxcslLA2dRrbGgDUQEWUEU39REI7ZI2QxqniUGk=',NULL,1,'admin','System','Administrator',1,1,'2026-12-07 09:55:52.766775','admin@ojt.local','ADMIN'),(9,'pbkdf2_sha256$1500000$OrqXUKVAXrbwe3yJAn0aI5$NmsN8Dojh5MGJdk2zzmTWXRHOvy+rkKJOGCFK5GhMcI=',NULL,0,'advisor1','Maria','Santos',0,1,'2026-12-07 09:55:54.242166','advisor1@ojt.local','ADVISOR'),(10,'pbkdf2_sha256$1500000$DhK5kGnRdsYnC1sBebsvWj$pTMSLu8O1r6scGufT9HqtCXjqRoKf/05qJiKCn4wQpY=',NULL,0,'advisor2','Ramon','Cruz',0,1,'2026-12-07 09:55:55.660009','advisor2@ojt.local','ADVISOR'),(11,'pbkdf2_sha256$1500000$qYbYBWFnC47pV3eQKeHBID$u0npgMfslKqtWtVu14c1lv4YIdAXstkeq5kR6bW/Wvk=',NULL,0,'student1','Joshua','Cantorna',0,1,'2026-12-07 09:55:57.366532','student1@ojt.local','STUDENT'),(12,'pbkdf2_sha256$1500000$vXcQK7l6UCd8StfPHWApVs$l06wECDDiH0XgqitbP5UVk/7GmIPwn9AAulxJ453aWI=',NULL,0,'student2','Andrea','Reyes',0,1,'2026-12-07 09:55:58.668136','student2@ojt.local','STUDENT'),(13,'pbkdf2_sha256$1500000$5nqak0IymuDN7TkIzeTeo4$OgvRD1maKf8yYjTaA03AsWYlPe9tq3rM4PseCsWSwHo=',NULL,0,'student3','Miguel','Torres',0,1,'2026-12-07 09:56:00.130011','student3@ojt.local','STUDENT'),(14,'pbkdf2_sha256$1500000$SGmo4LkyJ0a54LwHVTBVmQ$GtNo0qBNLiBKbjXZHuHA1TwqzKWSyaW+CqrvUOj4CsU=',NULL,0,'student4','Bea','Navarro',0,1,'2026-12-07 09:56:01.710645','student4@ojt.local','STUDENT');
/*!40000 ALTER TABLE `app_user` ENABLE KEYS */;

--
-- Table structure for table `app_user_groups`
--

DROP TABLE IF EXISTS `app_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `app_user_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `app_user_groups_user_id_group_id_73b8e940_uniq` (`user_id`,`group_id`),
  KEY `app_user_groups_group_id_e774d92c_fk_auth_group_id` (`group_id`),
  CONSTRAINT `app_user_groups_group_id_e774d92c_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `app_user_groups_user_id_e6f878f6_fk_app_user_id` FOREIGN KEY (`user_id`) REFERENCES `app_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `app_user_groups`
--

/*!40000 ALTER TABLE `app_user_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `app_user_groups` ENABLE KEYS */;

--
-- Table structure for table `app_user_user_permissions`
--

DROP TABLE IF EXISTS `app_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `app_user_user_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `app_user_user_permissions_user_id_permission_id_7c8316ce_uniq` (`user_id`,`permission_id`),
  KEY `app_user_user_permis_permission_id_4ef8e133_fk_auth_perm` (`permission_id`),
  CONSTRAINT `app_user_user_permis_permission_id_4ef8e133_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `app_user_user_permissions_user_id_24780b52_fk_app_user_id` FOREIGN KEY (`user_id`) REFERENCES `app_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `app_user_user_permissions`
--

/*!40000 ALTER TABLE `app_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `app_user_user_permissions` ENABLE KEYS */;

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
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

--
-- Dumping data for table `auth_group_permissions`
--

/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',3,'add_permission'),(6,'Can change permission',3,'change_permission'),(7,'Can delete permission',3,'delete_permission'),(8,'Can view permission',3,'view_permission'),(9,'Can add group',2,'add_group'),(10,'Can change group',2,'change_group'),(11,'Can delete group',2,'delete_group'),(12,'Can view group',2,'view_group'),(13,'Can add content type',4,'add_contenttype'),(14,'Can change content type',4,'change_contenttype'),(15,'Can delete content type',4,'delete_contenttype'),(16,'Can view content type',4,'view_contenttype'),(17,'Can add session',5,'add_session'),(18,'Can change session',5,'change_session'),(19,'Can delete session',5,'delete_session'),(20,'Can view session',5,'view_session'),(21,'Can add user',9,'add_user'),(22,'Can change user',9,'change_user'),(23,'Can delete user',9,'delete_user'),(24,'Can view user',9,'view_user'),(25,'Can add student profile',7,'add_studentprofile'),(26,'Can change student profile',7,'change_studentprofile'),(27,'Can delete student profile',7,'delete_studentprofile'),(28,'Can view student profile',7,'view_studentprofile'),(29,'Can add daily log',6,'add_dailylog'),(30,'Can change daily log',6,'change_dailylog'),(31,'Can delete daily log',6,'delete_dailylog'),(32,'Can view daily log',6,'view_dailylog'),(33,'Can add submission',8,'add_submission'),(34,'Can change submission',8,'change_submission'),(35,'Can delete submission',8,'delete_submission'),(36,'Can view submission',8,'view_submission');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext DEFAULT NULL,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) unsigned NOT NULL CHECK (`action_flag` >= 0),
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_app_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_app_user_id` FOREIGN KEY (`user_id`) REFERENCES `app_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_admin_log`
--

/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (1,'admin','logentry'),(6,'app','dailylog'),(7,'app','studentprofile'),(8,'app','submission'),(9,'app','user'),(2,'auth','group'),(3,'auth','permission'),(4,'contenttypes','contenttype'),(5,'sessions','session');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (1,'contenttypes','0001_initial','2026-12-07 09:53:00.142990'),(2,'contenttypes','0002_remove_content_type_name','2026-12-07 09:53:00.200379'),(3,'auth','0001_initial','2026-12-07 09:53:00.306627'),(4,'auth','0002_alter_permission_name_max_length','2026-12-07 09:53:00.326385'),(5,'auth','0003_alter_user_email_max_length','2026-12-07 09:53:00.336034'),(6,'auth','0004_alter_user_username_opts','2026-12-07 09:53:00.343065'),(7,'auth','0005_alter_user_last_login_null','2026-12-07 09:53:00.350971'),(8,'auth','0006_require_contenttypes_0002','2026-12-07 09:53:00.352486'),(9,'auth','0007_alter_validators_add_error_messages','2026-12-07 09:53:00.359041'),(10,'auth','0008_alter_user_username_max_length','2026-12-07 09:53:00.366057'),(11,'auth','0009_alter_user_last_name_max_length','2026-12-07 09:53:00.374025'),(12,'auth','0010_alter_group_name_max_length','2026-12-07 09:53:00.385152'),(13,'auth','0011_update_proxy_permissions','2026-12-07 09:53:00.392821'),(14,'auth','0012_alter_user_first_name_max_length','2026-12-07 09:53:00.400184'),(15,'app','0001_initial','2026-12-07 09:53:00.811907'),(16,'admin','0001_initial','2026-12-07 09:53:00.880320'),(17,'admin','0002_logentry_remove_auto_add','2026-12-07 09:53:00.896232'),(18,'admin','0003_logentry_add_action_flag_choices','2026-12-07 09:53:00.909277'),(19,'sessions','0001_initial','2026-12-07 09:53:00.920701'),(20,'app','0002_alter_submission_file','2026-12-07 10:00:19.062308');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
INSERT INTO `django_session` (`session_key`, `session_data`, `expire_date`) VALUES ('kmxmlnly98sa9pbcym9ndxdlfla3g3lz','.eJxVjDsOwjAQBe_iGln-xXYo6TmDtetd4wCKpTipEHeHSCmgfTPzXiLBtta0dV7SROIsnDj9bgj5wfMO6A7zrcnc5nWZUO6KPGiX10b8vBzu30GFXr81xgAGo2WbccDgNVMpzhvUTmtFY1FuHIMhpyBr8NmZkEP0kRHBEg_i_QHs3jgu:1xaVR5:MsyHTq-kQPtf8U9BvniGQojiMa2eb6zqCJm75gjacoM','2026-12-21 09:55:07.140253'),('qwkfpfoze7n4a75lz7bqg4nth7e5k2ru','.eJxVjEsOwiAYhO_C2hAKKOjSvWdo-F9SNZCUdmW8uyXpQncz883MW41pXfK4Np7HidRFWXX4zSDhk0sH9EjlXjXWsswT6F7RO236Volf1737d5BTy30tgtFbh94lYwIacQC8SYJBJAHFzR2Dh2DRuIjCLshZ-DQ4xkBefb4cHTlw:1xaVR3:X3h_HXdKpojUgxkvo5nQmtpI996pBuBiTEMt2-juShI','2026-12-21 09:55:05.466151'),('vzrqvq99k1z6m88yxcqkau30kywi8m8l','.eJxVjDsOwjAQBe_iGln-xXYo6TmDtetd4wCKpTipEHeHSCmgfTPzXiLBtta0dV7SROIsnDj9bgj5wfMO6A7zrcnc5nWZUO6KPGiX10b8vBzu30GFXr81xgAGo2WbccDgNVMpzhvUTmtFY1FuHIMhpyBr8NmZkEP0kRHBEg_i_QHs3jgu:1xaVR6:t7vublIrmZKAA62zwmlAO6SYB-PR2hdTOXLfAg5iWYg','2026-12-21 09:55:08.629914'),('yl953rpjy44ues684jfi0s93cl5cd3a2','.eJxVjDsOwjAQBe_iGln-xXYo6TmDtetd4wCKpTipEHeHSCmgfTPzXiLBtta0dV7SROIsnDj9bgj5wfMO6A7zrcnc5nWZUO6KPGiX10b8vBzu30GFXr81xgAGo2WbccDgNVMpzhvUTmtFY1FuHIMhpyBr8NmZkEP0kRHBEg_i_QHs3jgu:1xaVR1:QQH_8MeNqcJ6k0DE9vRyzBnaGsJ3sSjtAhLF1Fyp5Fs','2026-12-21 09:55:03.501233');
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;

--
-- Dumping routines for database 'ojt_manager'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-07 18:03:58
