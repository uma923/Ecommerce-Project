-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: ecom_data
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admindata`
--

DROP TABLE IF EXISTS `admindata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admindata` (
  `adminid` binary(16) NOT NULL,
  `admin_username` varchar(50) NOT NULL,
  `admin_email` varchar(50) NOT NULL,
  `admin_address` tinytext,
  `admin_phone` char(10) NOT NULL,
  `admin_password` varbinary(255) NOT NULL,
  `admin_profilepic` varchar(20) DEFAULT NULL,
  `agree` enum('on','off') DEFAULT NULL,
  PRIMARY KEY (`adminid`),
  UNIQUE KEY `admin_email` (`admin_email`),
  UNIQUE KEY `admin_phone` (`admin_phone`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admindata`
--

LOCK TABLES `admindata` WRITE;
/*!40000 ALTER TABLE `admindata` DISABLE KEYS */;
INSERT INTO `admindata` VALUES (_binary '¡7-∆ª\óà\0ˇF∫àß','uma','umamunakala923@gmail.com','Near sivalayam street,Enikepadu','7013693599',_binary '$2b$12$lE.SjtaNLHQsfFTlObx6Yety0WhuR2odBSXffbyfUTAMmwgbqC7Zy','M8gS4f.jpg','on');
/*!40000 ALTER TABLE `admindata` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `itemreviews`
--

DROP TABLE IF EXISTS `itemreviews`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `itemreviews` (
  `reviewid` int unsigned NOT NULL AUTO_INCREMENT,
  `rating` enum('1','2','3','4','5') NOT NULL,
  `reviewtext` longtext NOT NULL,
  `itemid` binary(16) NOT NULL,
  `userid` binary(16) NOT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`reviewid`),
  KEY `itemid` (`itemid`),
  KEY `userid` (`userid`),
  CONSTRAINT `itemreviews_ibfk_1` FOREIGN KEY (`itemid`) REFERENCES `items` (`itemid`),
  CONSTRAINT `itemreviews_ibfk_2` FOREIGN KEY (`userid`) REFERENCES `userdata` (`userid`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `itemreviews`
--

LOCK TABLES `itemreviews` WRITE;
/*!40000 ALTER TABLE `itemreviews` DISABLE KEYS */;
INSERT INTO `itemreviews` VALUES (1,'2','good',_binary '¸K\Ã7\π\Ï\0ˇF∫àß',_binary 'Ÿ®\ﬂ\÷k\û>\0ˇF∫àß','2025-12-16 14:39:10'),(2,'5','good',_binary '¸K\Ã7\π\Ï\0ˇF∫àß',_binary 'Ÿ®\ﬂ\÷k\û>\0ˇF∫àß','2025-12-16 14:39:19');
/*!40000 ALTER TABLE `itemreviews` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `items`
--

DROP TABLE IF EXISTS `items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `items` (
  `itemid` binary(16) NOT NULL,
  `item_name` longtext NOT NULL,
  `description` longtext,
  `about` longtext,
  `item_price` decimal(20,4) DEFAULT NULL,
  `item_quantity` bigint DEFAULT NULL,
  `item_category` enum('Home_appliences','electronics','fashion','grocery','toys','sport') DEFAULT NULL,
  `item_imgname` varchar(15) DEFAULT NULL,
  `added_by` binary(16) DEFAULT NULL,
  PRIMARY KEY (`itemid`),
  KEY `added_by` (`added_by`),
  CONSTRAINT `items_ibfk_1` FOREIGN KEY (`added_by`) REFERENCES `admindata` (`adminid`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `items`
--

LOCK TABLES `items` WRITE;
/*!40000 ALTER TABLE `items` DISABLE KEYS */;
INSERT INTO `items` VALUES (_binary '¸K\Ã7\π\Ï\0ˇF∫àß','traditional dresses','for temples','gowny',3200.0000,88,'fashion','R8hT5v.jpg',_binary '¡7-∆ª\óà\0ˇF∫àß'),(_binary '\‰kô\œ;\û>\0ˇF∫àß','Wooden Toys','karnataka Women toys','different colours',835.0000,2,'toys','H3pK0g.jpg',_binary '¡7-∆ª\óà\0ˇF∫àß'),(_binary '1n\Ã7\π\Ï\0ˇF∫àß','electronics machine','washing machine have 6.9 kg','5 star rating',31000.0000,99,'electronics','Z3mC8k.webp',_binary '¡7-∆ª\óà\0ˇF∫àß'),(_binary '9H±e\œd\û>\0ˇF∫àß','Cadbury Bournville Cranberry 50% Dark Chocolate Bars  (5 x 78 g)','16 Pcs In Each Box Truffles  (2 x 92.8 g)','Cadbury Bournville is a premium dark chocolate that delivers an intense, fine, and indulgent experience to lovers of dark chocolate! Each Bournville dark chocolate bar is made from the finest cocoa sourced from some of the best places around the world, perfectly roasted for an intense taste. Dark chocolate with lower quantities of sugar is known for its health benefits. Cadbury Bournville is made from the finest ingredients',689.0000,3,'grocery','B0yG3k.webp',_binary '¡7-∆ª\óà\0ˇF∫àß'),(_binary 'F√ø\œc\û>\0ˇF∫àß','Samsung Essential Series S3 55.88 cm','Full HD LED Backlit IPS Panel with D-Sub, HDMI Flat Monitor (LS22D300GAWXXL)  (Response Time: 5 ms, 100 Hz Refresh Rate)','Panel Type: IPS Panel\r\nScreen Resolution Type: Full HD\r\nBrightness: 250 nits\r\nResponse Time: 5 ms | Refresh Rate: 100 Hz\r\nHDMI Ports - 1',5678.0000,1,'electronics','R7qI2s.webp',_binary '¡7-∆ª\óà\0ˇF∫àß'),(_binary '\\]\"\“\Ã7\π\Ï\0ˇF∫àß','wall handling','to stick walls decorate','whity one',532.0000,57,'Home_appliences','V3hD4z.jpg',_binary '¡7-∆ª\óà\0ˇF∫àß'),(_binary 'èOˇ¢\œ<\û>\0ˇF∫àß','king Scooter','2 wheelers scooty','new model',500.0000,1,'toys','X1yO9e.jpg',_binary '¡7-∆ª\óà\0ˇF∫àß'),(_binary 'ó<èì\œX\û>\0ˇF∫àß','Amazon Brand - Jam & Honey Off Roader Rechargeable Remote Control Car | RC Car Monster Truck |4 Headlight Modes | in-Built Lithium Battery | C-Type Charging | Made in India - Graffiti Blue','Long Range: 2.4GHz remote car with a range of over 125 Feet. Enjoy smooth, interference-free control. Perfect for indoor and outdoor play\r\nExtended Play Time- In-Built 3.7V 1200mAh rechargeable Li-ion battery provides up to 75 minutes of continuous play on a full charge.\r\nMulti-Directional Movement & Drift This RC car isn‚Äôt just fast ‚Äî it‚Äôs fun! Drive forward, backward, left, right. Detailed design with vibrant painting\r\n4 different modes of dynamic headlight, adding a fun touch for night-time driving.\r\nEasy Charging - Features USB Type-C charging with included cable ‚Äî no need to remove the battery for charging! Anti-Skid off Roading Tyres. Ultra-smooth spring suspension Charging indicator with On/Off switch','Technical Details\r\nModel Number	‚ÄéVEFR5557GF\r\nAssembly Required	‚ÄéNo\r\nBatteries Required	‚ÄéYes\r\nBatteries Included	‚ÄéYes\r\ntech_spec_battery_description_toys	‚ÄéLithium-Ion\r\nMaterial Type(s)	‚ÄéPlastic\r\nColour	‚ÄéGraffiti Blue\r\nProduct Dimensions	‚Äé29 x 16 x 17 cm; 500 g\r\nBatteries	‚Äé1 Lithium Ion batteries required. (included)\r\nItem model number	‚ÄéVEFR5557GF\r\nManufacturer recommended age	‚Äé4 years and up\r\nManufacturer	‚ÄéVeva Toys Global Private Limited\r\nCountry of Origin	‚ÄéIndia\r\nItem Weight	‚Äé500 g',1990.0000,5000,'toys','Y0kN6h.jpg',_binary '¡7-∆ª\óà\0ˇF∫àß'),(_binary 'úLrà\œc\û>\0ˇF∫àß','ALPINO High Protein Combo, Chocolate Oats','ALPINO High Protein Combo, Chocolate Oats','Made With 100 Percent Roasted Peanuts\r\nThis product prides itself on simplicity and purity, with the primary ingredient being roasted peanuts. With no added sugar, salt, or hydrogenated oils, it maintains the genuine essence of peanuts without any unnecessary additives. It\'s also entirely non-GMO and gluten-free, ensuring that it aligns with various dietary preferences. By using only roasted peanuts, it offers a pure, robust, and unadulterated peanut flavour.',567.0000,16,'grocery','T2hL3i.webp',_binary '¡7-∆ª\óà\0ˇF∫àß'),(_binary 'ü \ƒ\”\œd\û>\0ˇF∫àß','shashank Wooden yellow thar key holder/Printed key holder/Key holder for wall/ Wood Key Holder','Home Decor Items Are Known As One Of The Most Inexpensive And Functional Elements That Help Adorn Your Home In The Best Possible Manner. Key Holders\" are likely key holders specifically designed or marketed for use with art collections or exhibitions. It\'s possible that these key holders offer specific features or benefits for managing keys for art assets, such as increased security, ease of use, or the ability to quickly access keys in an emergency situation.','Wood\r\nNumber of Hooks: 5\r\nColor: Yellow',20356.0000,99,'Home_appliences','R5nZ1i.webp',_binary '¡7-∆ª\óà\0ˇF∫àß'),(_binary '\Ù”ó\Ã6\π\Ï\0ˇF∫àß','dresses','wedding wear','whity mood',5500.0000,55,'fashion','R7tE1t.jpg',_binary '¡7-∆ª\óà\0ˇF∫àß');
/*!40000 ALTER TABLE `items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `order_id` int unsigned DEFAULT NULL,
  `itemid` binary(16) DEFAULT NULL,
  `item_name` longtext,
  `item_price` decimal(20,4) DEFAULT NULL,
  `quantity` int unsigned DEFAULT NULL,
  `subtotal` decimal(10,2) DEFAULT NULL,
  `category` enum('Home_appliences','electronics','fashion','grocery','toys','sports') DEFAULT NULL,
  `img_name` varchar(15) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `order_id` (`order_id`),
  KEY `itemid` (`itemid`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`),
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`itemid`) REFERENCES `items` (`itemid`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,8,_binary '¸K\Ã7\π\Ï\0ˇF∫àß','traditional dresses',3200.0000,1,3200.00,'fashion','R8hT5v.jpg'),(2,8,_binary '\‰kô\œ;\û>\0ˇF∫àß','Wooden Toys',835.0000,1,835.00,'toys','H3pK0g.jpg'),(3,9,_binary '¸K\Ã7\π\Ï\0ˇF∫àß','traditional dresses',3200.0000,1,3200.00,'fashion','R8hT5v.jpg'),(4,10,_binary '\‰kô\œ;\û>\0ˇF∫àß','Wooden Toys',835.0000,1,835.00,'toys','H3pK0g.jpg'),(5,11,_binary '¸K\Ã7\π\Ï\0ˇF∫àß','traditional dresses',3200.0000,1,3200.00,'fashion','R8hT5v.jpg'),(6,12,_binary '¸K\Ã7\π\Ï\0ˇF∫àß','traditional dresses',3200.0000,1,3200.00,'fashion','R8hT5v.jpg');
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `razorpay_orderid` varchar(100) NOT NULL,
  `razorpay_paymentid` varchar(100) NOT NULL,
  `user` binary(16) DEFAULT NULL,
  `total_amount` decimal(10,2) DEFAULT NULL,
  `delivery` decimal(10,2) DEFAULT NULL,
  `tax` decimal(10,2) DEFAULT NULL,
  `grand_total` decimal(10,2) DEFAULT NULL,
  `status` varchar(30) DEFAULT 'paid',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `user` (`user`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`user`) REFERENCES `userdata` (`userid`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (8,'order_RqFIeKpVV9nBF2','pay_RqFM4NwaYIiG2D',_binary 'Ÿ®\ﬂ\÷k\û>\0ˇF∫àß',4035.00,40.00,201.75,4276.75,'paid','2025-12-11 14:28:31'),(9,'order_RqdXuoUR7mDftJ','pay_RqdYDEH9EVzPCT',_binary 'Ÿ®\ﬂ\÷k\û>\0ˇF∫àß',3200.00,40.00,160.00,3400.00,'paid','2025-12-12 14:08:39'),(10,'order_RqdYfuj5EqHrbh','pay_RqdZArcK4gafFM',_binary 'Ÿ®\ﬂ\÷k\û>\0ˇF∫àß',835.00,40.00,41.75,916.75,'paid','2025-12-12 14:09:34'),(11,'order_Rqdctd5Nj3sIlV','pay_RqddBB6gPtjGT7',_binary 'Ÿ®\ﬂ\÷k\û>\0ˇF∫àß',3200.00,40.00,160.00,3400.00,'paid','2025-12-12 14:13:22'),(12,'order_RqdgAQjVCO7xLt','pay_RqdgOCHrPvpJ3n',_binary 'Ÿ®\ﬂ\÷k\û>\0ˇF∫àß',3200.00,40.00,160.00,3400.00,'paid','2025-12-12 14:16:25');
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `userdata`
--

DROP TABLE IF EXISTS `userdata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `userdata` (
  `userid` binary(16) NOT NULL,
  `username` varchar(50) NOT NULL,
  `useremail` varchar(50) NOT NULL,
  `userphone_no` varchar(20) NOT NULL,
  `usergender` enum('Male','Female','Other') DEFAULT NULL,
  `useraddress` text,
  `userpassword` varbinary(255) NOT NULL,
  PRIMARY KEY (`userid`),
  UNIQUE KEY `useremail` (`useremail`),
  UNIQUE KEY `userphone_no` (`userphone_no`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `userdata`
--

LOCK TABLES `userdata` WRITE;
/*!40000 ALTER TABLE `userdata` DISABLE KEYS */;
INSERT INTO `userdata` VALUES (_binary 'Ÿ®\ﬂ\÷k\û>\0ˇF∫àß','Neelima','kollineelima889@gmail.com','07013693599','Female','Enikepadu',_binary '$2b$12$zKd5/V8Y8OgIErHc4jj0h.VicEMolStVbdD7Q55xXl4Df2ts9e53K'),(_binary 'Kj©\œa\û>\0ˇF∫àß','Munakala','munakalauma73@gmail.com','9505557679','Female','Enikepadu',_binary 'POI@12345');
/*!40000 ALTER TABLE `userdata` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-12-17 14:47:56
