-- MySQL dump 10.13  Distrib 5.7.44, for osx10.18 (x86_64)
--
-- Host: localhost    Database: diplom
-- ------------------------------------------------------
-- Server version	5.7.44

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `MARKET_PROD`
--

DROP TABLE IF EXISTS `MARKET_PROD`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `MARKET_PROD` (
  `id_mp` int(6) unsigned zerofill NOT NULL AUTO_INCREMENT,
  `id_market` int(6) unsigned NOT NULL,
  `id_prod` int(6) unsigned NOT NULL,
  `id_pokaz` int(6) unsigned NOT NULL,
  `id_per` int(6) unsigned NOT NULL,
  `val_pokaz` float(12,5) DEFAULT NULL,
  PRIMARY KEY (`id_mp`),
  UNIQUE KEY `id_mp` (`id_mp`),
  UNIQUE KEY `uk_market_prod_unique` (`id_market`,`id_prod`,`id_pokaz`,`id_per`),
  KEY `fk_market_prod_prod` (`id_prod`),
  KEY `fk_market_prod_pokaz` (`id_pokaz`),
  KEY `fk_market_prod_period` (`id_per`),
  CONSTRAINT `fk_market_prod_market` FOREIGN KEY (`id_market`) REFERENCES `MARKET` (`ID_MARKET`),
  CONSTRAINT `fk_market_prod_period` FOREIGN KEY (`id_per`) REFERENCES `PERIOD` (`id_per`),
  CONSTRAINT `fk_market_prod_pokaz` FOREIGN KEY (`id_pokaz`) REFERENCES `POKAZ` (`id_pokaz`),
  CONSTRAINT `fk_market_prod_prod` FOREIGN KEY (`id_prod`) REFERENCES `PROD` (`id_prod`)
) ENGINE=InnoDB AUTO_INCREMENT=1488 DEFAULT CHARSET=cp1251 AVG_ROW_LENGTH=50;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `external_mapping`
--

DROP TABLE IF EXISTS `external_mapping`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `external_mapping` (
  `ext_id_prod` int(6) unsigned NOT NULL,
  `int_id_prod` int(6) unsigned NOT NULL,
  `note` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`ext_id_prod`,`int_id_prod`),
  KEY `fk_ext_mapping_int_prod` (`int_id_prod`),
  CONSTRAINT `fk_ext_mapping_ext_prod` FOREIGN KEY (`ext_id_prod`) REFERENCES `PROD` (`id_prod`),
  CONSTRAINT `fk_ext_mapping_int_prod` FOREIGN KEY (`int_id_prod`) REFERENCES `PROD` (`id_prod`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `gen_itog`
--

DROP TABLE IF EXISTS `gen_itog`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `gen_itog` (
  `id_gi` int(6) unsigned zerofill NOT NULL AUTO_INCREMENT,
  `id_pokaz` int(6) unsigned NOT NULL,
  `id_per` int(6) unsigned NOT NULL,
  `z_pokaz` float(12,5) NOT NULL,
  PRIMARY KEY (`id_gi`),
  UNIQUE KEY `id_gi` (`id_gi`)
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=cp1251;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `market`
--

DROP TABLE IF EXISTS `market`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `market` (
  `ID_MARKET` int(6) unsigned zerofill NOT NULL AUTO_INCREMENT,
  `NAM_MARKET` varchar(150) NOT NULL,
  PRIMARY KEY (`ID_MARKET`),
  UNIQUE KEY `ID_MARKET` (`ID_MARKET`)
) ENGINE=InnoDB AUTO_INCREMENT=9004 DEFAULT CHARSET=cp1251;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `market_itog`
--

DROP TABLE IF EXISTS `market_itog`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `market_itog` (
  `id_mi` int(6) unsigned zerofill NOT NULL AUTO_INCREMENT,
  `id_market` int(6) unsigned NOT NULL,
  `id_pokaz` int(6) unsigned NOT NULL,
  `id_per` int(6) unsigned NOT NULL,
  `znch_pokaz` float(12,5) DEFAULT NULL,
  PRIMARY KEY (`id_mi`),
  UNIQUE KEY `id_mi` (`id_mi`)
) ENGINE=InnoDB AUTO_INCREMENT=82 DEFAULT CHARSET=cp1251;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `period`
--

DROP TABLE IF EXISTS `period`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `period` (
  `id_per` int(6) unsigned zerofill NOT NULL AUTO_INCREMENT,
  `god` int(4) unsigned NOT NULL,
  `kvrt` int(1) unsigned NOT NULL,
  PRIMARY KEY (`id_per`),
  UNIQUE KEY `id_per` (`id_per`)
) ENGINE=InnoDB AUTO_INCREMENT=20255 DEFAULT CHARSET=cp1251;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `pokaz`
--

DROP TABLE IF EXISTS `pokaz`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `pokaz` (
  `id_pokaz` int(6) unsigned zerofill NOT NULL AUTO_INCREMENT,
  `nam_pokaz` varchar(150) NOT NULL,
  `ed_izm_p` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id_pokaz`),
  UNIQUE KEY `id_pokaz` (`id_pokaz`)
) ENGINE=InnoDB AUTO_INCREMENT=104 DEFAULT CHARSET=cp1251;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `prod`
--

DROP TABLE IF EXISTS `prod`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `prod` (
  `id_prod` int(6) unsigned zerofill NOT NULL AUTO_INCREMENT,
  `nam_prod` varchar(150) NOT NULL,
  PRIMARY KEY (`id_prod`),
  UNIQUE KEY `id_prod` (`id_prod`)
) ENGINE=InnoDB AUTO_INCREMENT=9105 DEFAULT CHARSET=cp1251 AVG_ROW_LENGTH=4096;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `prod_itog`
--

DROP TABLE IF EXISTS `prod_itog`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `prod_itog` (
  `id_pi` int(6) unsigned zerofill NOT NULL AUTO_INCREMENT,
  `id_prod` int(6) unsigned NOT NULL,
  `id_pokaz` int(6) unsigned NOT NULL,
  `id_per` int(6) unsigned NOT NULL,
  `zn_pokaz` float(12,5) DEFAULT NULL,
  PRIMARY KEY (`id_pi`),
  UNIQUE KEY `id_pi` (`id_pi`)
) ENGINE=InnoDB AUTO_INCREMENT=131 DEFAULT CHARSET=cp1251;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping routines for database 'diplom'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-11-04 10:09:13
