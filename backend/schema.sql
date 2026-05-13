-- MySQL dump 10.13  Distrib 8.0.45, for Linux (x86_64)
--
-- Host: localhost    Database: edututor_db
-- ------------------------------------------------------
-- Server version	8.0.45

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
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=113 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `battle_battle`
--

DROP TABLE IF EXISTS `battle_battle`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `battle_battle` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `grade_level` int NOT NULL,
  `question_ids` json NOT NULL,
  `status` varchar(20) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `expires_at` datetime(6) DEFAULT NULL,
  `challenger_id` bigint NOT NULL,
  `opponent_id` bigint NOT NULL,
  `winner_id` bigint DEFAULT NULL,
  `subject` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `battle_battle_challenger_id_634e7828_fk_users_customuser_id` (`challenger_id`),
  KEY `battle_battle_opponent_id_bae23f1a_fk_users_customuser_id` (`opponent_id`),
  KEY `battle_battle_winner_id_dfc09016_fk_users_customuser_id` (`winner_id`),
  CONSTRAINT `battle_battle_challenger_id_634e7828_fk_users_customuser_id` FOREIGN KEY (`challenger_id`) REFERENCES `users_customuser` (`id`),
  CONSTRAINT `battle_battle_opponent_id_bae23f1a_fk_users_customuser_id` FOREIGN KEY (`opponent_id`) REFERENCES `users_customuser` (`id`),
  CONSTRAINT `battle_battle_winner_id_dfc09016_fk_users_customuser_id` FOREIGN KEY (`winner_id`) REFERENCES `users_customuser` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `battle_battleresult`
--

DROP TABLE IF EXISTS `battle_battleresult`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `battle_battleresult` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `score` int NOT NULL,
  `correct_count` int NOT NULL,
  `total_time` double NOT NULL,
  `answer_log` json NOT NULL,
  `submitted_at` datetime(6) NOT NULL,
  `battle_id` bigint NOT NULL,
  `player_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `battle_battleresult_battle_id_player_id_a2ffa88a_uniq` (`battle_id`,`player_id`),
  KEY `battle_battleresult_player_id_61e10291_fk_users_customuser_id` (`player_id`),
  CONSTRAINT `battle_battleresult_battle_id_46cc28dc_fk_battle_battle_id` FOREIGN KEY (`battle_id`) REFERENCES `battle_battle` (`id`),
  CONSTRAINT `battle_battleresult_player_id_61e10291_fk_users_customuser_id` FOREIGN KEY (`player_id`) REFERENCES `users_customuser` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `chat_chatthread`
--

DROP TABLE IF EXISTS `chat_chatthread`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `chat_chatthread` (
  `id` char(32) NOT NULL,
  `title` varchar(255) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `subject_id` bigint DEFAULT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `chat_chatthread_subject_id_e78723ba_fk_subjects_subject_id` (`subject_id`),
  KEY `chat_chatthread_user_id_12a70fac_fk_users_customuser_id` (`user_id`),
  CONSTRAINT `chat_chatthread_subject_id_e78723ba_fk_subjects_subject_id` FOREIGN KEY (`subject_id`) REFERENCES `subjects_subject` (`id`),
  CONSTRAINT `chat_chatthread_user_id_12a70fac_fk_users_customuser_id` FOREIGN KEY (`user_id`) REFERENCES `users_customuser` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `chat_message`
--

DROP TABLE IF EXISTS `chat_message`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `chat_message` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `role` varchar(20) NOT NULL,
  `content` longtext NOT NULL,
  `tokens_used` int DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `user_id` bigint NOT NULL,
  `thread_id` char(32) DEFAULT NULL,
  `source_metadata` json NOT NULL DEFAULT (_utf8mb4'{}'),
  PRIMARY KEY (`id`),
  KEY `chat_message_user_id_a47c01bb_fk_users_customuser_id` (`user_id`),
  KEY `chat_message_thread_id_6a43dfba_fk_chat_chatthread_id` (`thread_id`),
  CONSTRAINT `chat_message_thread_id_6a43dfba_fk_chat_chatthread_id` FOREIGN KEY (`thread_id`) REFERENCES `chat_chatthread` (`id`),
  CONSTRAINT `chat_message_user_id_a47c01bb_fk_users_customuser_id` FOREIGN KEY (`user_id`) REFERENCES `users_customuser` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=41 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `curriculum_chapter`
--

DROP TABLE IF EXISTS `curriculum_chapter`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `curriculum_chapter` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `description` longtext,
  `order_num` int DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `subject_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `curriculum_chapter_subject_id_ffd9643e_fk_subjects_subject_id` (`subject_id`),
  CONSTRAINT `curriculum_chapter_subject_id_ffd9643e_fk_subjects_subject_id` FOREIGN KEY (`subject_id`) REFERENCES `subjects_subject` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=353 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `curriculum_lesson`
--

DROP TABLE IF EXISTS `curriculum_lesson`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `curriculum_lesson` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `content` longtext,
  `order_num` int DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `chapter_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `curriculum_lesson_chapter_id_0df38fc8_fk_curriculum_chapter_id` (`chapter_id`),
  CONSTRAINT `curriculum_lesson_chapter_id_0df38fc8_fk_curriculum_chapter_id` FOREIGN KEY (`chapter_id`) REFERENCES `curriculum_chapter` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=1338 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `curriculum_topic`
--

DROP TABLE IF EXISTS `curriculum_topic`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `curriculum_topic` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `content` longtext,
  `order_num` int NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `lesson_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `curriculum_topic_lesson_id_27105f16_fk_curriculum_lesson_id` (`lesson_id`),
  CONSTRAINT `curriculum_topic_lesson_id_27105f16_fk_curriculum_lesson_id` FOREIGN KEY (`lesson_id`) REFERENCES `curriculum_lesson` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=721 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_users_customuser_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_users_customuser_id` FOREIGN KEY (`user_id`) REFERENCES `users_customuser` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=57 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `gamification_badge`
--

DROP TABLE IF EXISTS `gamification_badge`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gamification_badge` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `description` longtext NOT NULL,
  `icon_url` varchar(255) DEFAULT NULL,
  `requirement_value` int NOT NULL,
  `category` varchar(20) NOT NULL,
  `code` varchar(50) NOT NULL,
  `criteria_type` varchar(50) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=31 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `gamification_dailyquest`
--

DROP TABLE IF EXISTS `gamification_dailyquest`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gamification_dailyquest` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `question_text` longtext NOT NULL,
  `options` json NOT NULL,
  `correct_answer` varchar(1) NOT NULL,
  `explanation` longtext,
  `grade_level` int NOT NULL,
  `date` date NOT NULL,
  `subject_id` bigint DEFAULT NULL,
  `floor_level` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `gamification_dailyqu_subject_id_97f8934a_fk_subjects_` (`subject_id`),
  CONSTRAINT `gamification_dailyqu_subject_id_97f8934a_fk_subjects_` FOREIGN KEY (`subject_id`) REFERENCES `subjects_subject` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=61 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `gamification_storeitem`
--

DROP TABLE IF EXISTS `gamification_storeitem`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gamification_storeitem` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `slug` varchar(50) NOT NULL,
  `description` longtext NOT NULL,
  `price_gems` int NOT NULL,
  `item_type` varchar(20) NOT NULL,
  `icon_name` varchar(50) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `slug` (`slug`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `gamification_userbadge`
--

DROP TABLE IF EXISTS `gamification_userbadge`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gamification_userbadge` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `earned_at` datetime(6) NOT NULL,
  `badge_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `gamification_userbadge_user_id_badge_id_4ed312f7_uniq` (`user_id`,`badge_id`),
  KEY `gamification_userbad_badge_id_d544c9cb_fk_gamificat` (`badge_id`),
  CONSTRAINT `gamification_userbad_badge_id_d544c9cb_fk_gamificat` FOREIGN KEY (`badge_id`) REFERENCES `gamification_badge` (`id`),
  CONSTRAINT `gamification_userbadge_user_id_6f451a69_fk_users_customuser_id` FOREIGN KEY (`user_id`) REFERENCES `users_customuser` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `gamification_userinventory`
--

DROP TABLE IF EXISTS `gamification_userinventory`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gamification_userinventory` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `quantity` int NOT NULL,
  `acquired_at` datetime(6) NOT NULL,
  `is_used` tinyint(1) NOT NULL,
  `item_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `gamification_userinv_item_id_4348a532_fk_gamificat` (`item_id`),
  KEY `gamification_userinv_user_id_8fc91616_fk_users_cus` (`user_id`),
  CONSTRAINT `gamification_userinv_item_id_4348a532_fk_gamificat` FOREIGN KEY (`item_id`) REFERENCES `gamification_storeitem` (`id`),
  CONSTRAINT `gamification_userinv_user_id_8fc91616_fk_users_cus` FOREIGN KEY (`user_id`) REFERENCES `users_customuser` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `gamification_userstat`
--

DROP TABLE IF EXISTS `gamification_userstat`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gamification_userstat` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `lessons_completed` int NOT NULL,
  `perfect_quizzes` int NOT NULL,
  `total_xp` int NOT NULL,
  `pvp_wins` int NOT NULL,
  `pvp_games_played` int NOT NULL,
  `max_win_streak` int NOT NULL,
  `tower_floor_reached` int NOT NULL,
  `chat_messages_count` int NOT NULL,
  `ai_explanations_requested` int NOT NULL,
  `gems_earned` int NOT NULL,
  `login_streak` int NOT NULL,
  `last_login_date` date DEFAULT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  CONSTRAINT `gamification_userstat_user_id_f7097b0c_fk_users_customuser_id` FOREIGN KEY (`user_id`) REFERENCES `users_customuser` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `quiz_answer`
--

DROP TABLE IF EXISTS `quiz_answer`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `quiz_answer` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `answer_text` longtext NOT NULL,
  `is_correct` tinyint(1) NOT NULL,
  `order_num` int NOT NULL,
  `question_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `quiz_answer_question_id_26edde8a_fk_quiz_question_id` (`question_id`),
  CONSTRAINT `quiz_answer_question_id_26edde8a_fk_quiz_question_id` FOREIGN KEY (`question_id`) REFERENCES `quiz_question` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=125 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `quiz_question`
--

DROP TABLE IF EXISTS `quiz_question`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `quiz_question` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `question_text` longtext NOT NULL,
  `question_type` varchar(50) NOT NULL,
  `order_num` int DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `quiz_id` bigint NOT NULL,
  `chapter_title` varchar(255) DEFAULT NULL,
  `explanation` longtext,
  `difficulty_level` int NOT NULL,
  `topic_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `quiz_question_quiz_id_b7429966_fk_quiz_quiz_id` (`quiz_id`),
  KEY `quiz_question_topic_id_60c95c20_fk_curriculum_topic_id` (`topic_id`),
  CONSTRAINT `quiz_question_quiz_id_b7429966_fk_quiz_quiz_id` FOREIGN KEY (`quiz_id`) REFERENCES `quiz_quiz` (`id`),
  CONSTRAINT `quiz_question_topic_id_60c95c20_fk_curriculum_topic_id` FOREIGN KEY (`topic_id`) REFERENCES `curriculum_topic` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=32 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `quiz_quiz`
--

DROP TABLE IF EXISTS `quiz_quiz`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `quiz_quiz` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `description` longtext,
  `difficulty` varchar(20) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `subject_id` bigint NOT NULL,
  `passing_score` int NOT NULL,
  `quiz_type` varchar(20) NOT NULL,
  `related_document_id` bigint DEFAULT NULL,
  `chapter_coverage` json NOT NULL DEFAULT (_utf8mb4'[]'),
  PRIMARY KEY (`id`),
  KEY `quiz_quiz_subject_id_cd3c416e_fk_subjects_subject_id` (`subject_id`),
  KEY `quiz_quiz_related_document_id_e1fec1f8_fk_subjects_` (`related_document_id`),
  CONSTRAINT `quiz_quiz_related_document_id_e1fec1f8_fk_subjects_` FOREIGN KEY (`related_document_id`) REFERENCES `subjects_subjectdocument` (`id`),
  CONSTRAINT `quiz_quiz_subject_id_cd3c416e_fk_subjects_subject_id` FOREIGN KEY (`subject_id`) REFERENCES `subjects_subject` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `quiz_quizsubmission`
--

DROP TABLE IF EXISTS `quiz_quizsubmission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `quiz_quizsubmission` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `score` decimal(5,2) DEFAULT NULL,
  `submitted_at` datetime(6) NOT NULL,
  `quiz_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  `answers_data` json NOT NULL DEFAULT (_utf8mb4'{}'),
  `passed` tinyint(1) NOT NULL,
  `wrong_chapters` json NOT NULL DEFAULT (_utf8mb4'[]'),
  PRIMARY KEY (`id`),
  KEY `quiz_quizsubmission_quiz_id_20764915_fk_quiz_quiz_id` (`quiz_id`),
  KEY `quiz_quizsubmission_user_id_052a3664_fk_users_customuser_id` (`user_id`),
  CONSTRAINT `quiz_quizsubmission_quiz_id_20764915_fk_quiz_quiz_id` FOREIGN KEY (`quiz_id`) REFERENCES `quiz_quiz` (`id`),
  CONSTRAINT `quiz_quizsubmission_user_id_052a3664_fk_users_customuser_id` FOREIGN KEY (`user_id`) REFERENCES `users_customuser` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `subjects_subject`
--

DROP TABLE IF EXISTS `subjects_subject`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `subjects_subject` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(50) NOT NULL,
  `description` longtext,
  `icon_url` longtext,
  `grade_level` int NOT NULL,
  `page_offset` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `subjects_subject_name_grade_level_abb2349a_uniq` (`name`,`grade_level`)
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `subjects_subjectdocument`
--

DROP TABLE IF EXISTS `subjects_subjectdocument`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `subjects_subjectdocument` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `content` longtext,
  `uploaded_at` datetime(6) NOT NULL,
  `subject_id` bigint NOT NULL,
  `pdf_file` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `subjects_subjectdocu_subject_id_4329f0f9_fk_subjects_` (`subject_id`),
  CONSTRAINT `subjects_subjectdocu_subject_id_4329f0f9_fk_subjects_` FOREIGN KEY (`subject_id`) REFERENCES `subjects_subject` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users_customuser`
--

DROP TABLE IF EXISTS `users_customuser`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users_customuser` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `role` varchar(10) NOT NULL,
  `created_at` datetime(6) DEFAULT NULL,
  `updated_at` datetime(6) DEFAULT NULL,
  `grade_level` int NOT NULL,
  `last_quest_date` date DEFAULT NULL,
  `total_xp` int NOT NULL,
  `rank` varchar(50) NOT NULL,
  `current_streak` int NOT NULL,
  `completed_quests` json NOT NULL DEFAULT (_utf8mb4'[]'),
  `ai_preferences` longtext NOT NULL DEFAULT (_utf8mb4''),
  `is_global_history_enabled` tinyint(1) NOT NULL,
  `gems` int NOT NULL,
  `max_streak` int NOT NULL,
  `avatar_url` varchar(500) NOT NULL,
  `full_name` varchar(255) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users_customuser_groups`
--

DROP TABLE IF EXISTS `users_customuser_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users_customuser_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `customuser_id` bigint NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `users_customuser_groups_customuser_id_group_id_76b619e3_uniq` (`customuser_id`,`group_id`),
  KEY `users_customuser_groups_group_id_01390b14_fk_auth_group_id` (`group_id`),
  CONSTRAINT `users_customuser_gro_customuser_id_958147bf_fk_users_cus` FOREIGN KEY (`customuser_id`) REFERENCES `users_customuser` (`id`),
  CONSTRAINT `users_customuser_groups_group_id_01390b14_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users_customuser_user_permissions`
--

DROP TABLE IF EXISTS `users_customuser_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users_customuser_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `customuser_id` bigint NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `users_customuser_user_pe_customuser_id_permission_7a7debf6_uniq` (`customuser_id`,`permission_id`),
  KEY `users_customuser_use_permission_id_baaa2f74_fk_auth_perm` (`permission_id`),
  CONSTRAINT `users_customuser_use_customuser_id_5771478b_fk_users_cus` FOREIGN KEY (`customuser_id`) REFERENCES `users_customuser` (`id`),
  CONSTRAINT `users_customuser_use_permission_id_baaa2f74_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users_learningpath`
--

DROP TABLE IF EXISTS `users_learningpath`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users_learningpath` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `user_id` bigint NOT NULL,
  `ai_feedback` longtext NOT NULL DEFAULT (_utf8mb4''),
  `pre_test_score` decimal(5,2) DEFAULT NULL,
  `status` varchar(20) NOT NULL,
  `strategy` varchar(20) NOT NULL,
  `subject_id` bigint DEFAULT NULL,
  `chapter_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `users_learningpath_subject_id_b10e1ec2_fk_subjects_subject_id` (`subject_id`),
  KEY `users_learningpath_user_id_8006e13d` (`user_id`),
  KEY `users_learningpath_chapter_id_0330f812_fk_curriculum_chapter_id` (`chapter_id`),
  CONSTRAINT `users_learningpath_chapter_id_0330f812_fk_curriculum_chapter_id` FOREIGN KEY (`chapter_id`) REFERENCES `curriculum_chapter` (`id`),
  CONSTRAINT `users_learningpath_subject_id_b10e1ec2_fk_subjects_subject_id` FOREIGN KEY (`subject_id`) REFERENCES `subjects_subject` (`id`),
  CONSTRAINT `users_learningpath_user_id_8006e13d_fk_users_customuser_id` FOREIGN KEY (`user_id`) REFERENCES `users_customuser` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users_learningpathitem`
--

DROP TABLE IF EXISTS `users_learningpathitem`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users_learningpathitem` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `item_type` varchar(10) NOT NULL,
  `order_num` int NOT NULL,
  `is_unlocked` tinyint(1) NOT NULL,
  `learning_path_id` bigint NOT NULL,
  `lesson_id` bigint DEFAULT NULL,
  `quiz_id` bigint DEFAULT NULL,
  `topic_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `users_learningpathit_learning_path_id_d140fca5_fk_users_lea` (`learning_path_id`),
  KEY `users_learningpathit_lesson_id_2301eb82_fk_curriculu` (`lesson_id`),
  KEY `users_learningpathitem_quiz_id_f72a410e_fk_quiz_quiz_id` (`quiz_id`),
  KEY `users_learningpathitem_topic_id_e9db31ad_fk_curriculum_topic_id` (`topic_id`),
  CONSTRAINT `users_learningpathit_learning_path_id_d140fca5_fk_users_lea` FOREIGN KEY (`learning_path_id`) REFERENCES `users_learningpath` (`id`),
  CONSTRAINT `users_learningpathit_lesson_id_2301eb82_fk_curriculu` FOREIGN KEY (`lesson_id`) REFERENCES `curriculum_lesson` (`id`),
  CONSTRAINT `users_learningpathitem_quiz_id_f72a410e_fk_quiz_quiz_id` FOREIGN KEY (`quiz_id`) REFERENCES `quiz_quiz` (`id`),
  CONSTRAINT `users_learningpathitem_topic_id_e9db31ad_fk_curriculum_topic_id` FOREIGN KEY (`topic_id`) REFERENCES `curriculum_topic` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=59 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users_learningprogress`
--

DROP TABLE IF EXISTS `users_learningprogress`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users_learningprogress` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `status` varchar(20) NOT NULL,
  `score` decimal(5,2) DEFAULT NULL,
  `completed_at` datetime(6) DEFAULT NULL,
  `learning_path_item_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  `error_tags` json NOT NULL DEFAULT (_utf8mb4'[]'),
  `mastery_level` varchar(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `users_learningprogress_user_id_learning_path_it_c36bb0d2_uniq` (`user_id`,`learning_path_item_id`),
  KEY `users_learningprogre_learning_path_item_i_bb3d45a5_fk_users_lea` (`learning_path_item_id`),
  CONSTRAINT `users_learningprogre_learning_path_item_i_bb3d45a5_fk_users_lea` FOREIGN KEY (`learning_path_item_id`) REFERENCES `users_learningpathitem` (`id`),
  CONSTRAINT `users_learningprogress_user_id_86e6dda3_fk_users_customuser_id` FOREIGN KEY (`user_id`) REFERENCES `users_customuser` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-05-06 13:42:07
