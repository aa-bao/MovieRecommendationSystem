/*
 Navicat Premium Dump SQL

 Source Server         : mysql8
 Source Server Type    : MySQL
 Source Server Version : 80036 (8.0.36)
 Source Host           : localhost:3306
 Source Schema         : movie_recommendation

 Target Server Type    : MySQL
 Target Server Version : 80036 (8.0.36)
 File Encoding         : 65001

 Date: 04/02/2026 20:43:51
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for comments
-- ----------------------------
DROP TABLE IF EXISTS `comments`;
CREATE TABLE `comments`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `movie_id` int NOT NULL,
  `content` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `create_time` datetime NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `ix_comments_user_id`(`user_id` ASC) USING BTREE,
  INDEX `ix_comments_movie_id`(`movie_id` ASC) USING BTREE,
  CONSTRAINT `comments_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `comments_ibfk_2` FOREIGN KEY (`movie_id`) REFERENCES `movies` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 14 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of comments
-- ----------------------------
INSERT INTO `comments` VALUES (1, 1, 2, '阿凡达', '2026-02-03 16:41:41');
INSERT INTO `comments` VALUES (2, 1, 2, '斯蒂芬森', '2026-02-03 16:41:43');
INSERT INTO `comments` VALUES (3, 1, 2, '潍坊潍坊', '2026-02-03 16:41:54');
INSERT INTO `comments` VALUES (4, 1, 2, '是的发烧地方', '2026-02-03 16:41:57');
INSERT INTO `comments` VALUES (5, 1, 2, 'fgsdfggds f', '2026-02-03 16:48:25');
INSERT INTO `comments` VALUES (6, 1, 2, '21341分', '2026-02-03 16:48:30');
INSERT INTO `comments` VALUES (7, 1, 1, '24′个让', '2026-02-03 17:29:29');
INSERT INTO `comments` VALUES (8, 1, 5, '而噶二哥', '2026-02-03 17:29:44');
INSERT INTO `comments` VALUES (9, 1, 3, 'awefawef', '2026-02-04 08:40:05');
INSERT INTO `comments` VALUES (10, 1, 3, 'awfeawefawefawefawef', '2026-02-04 08:40:07');
INSERT INTO `comments` VALUES (11, 1, 3, 'fawefasdfasvaewqvas q2efqwv a2f', '2026-02-04 08:40:10');
INSERT INTO `comments` VALUES (12, 1, 3, 'asdvcasdf24 evqwv', '2026-02-04 08:40:12');
INSERT INTO `comments` VALUES (13, 1, 3, 'awec aef12gv', '2026-02-04 08:40:14');

-- ----------------------------
-- Table structure for movie_categories_rel
-- ----------------------------
DROP TABLE IF EXISTS `movie_categories_rel`;
CREATE TABLE `movie_categories_rel`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `movie_id` int NOT NULL COMMENT '关联电影ID',
  `category_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '类别名称 (如: 剧情, 动作, 科幻)',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `movie_id`(`movie_id` ASC) USING BTREE,
  CONSTRAINT `movie_categories_rel_ibfk_1` FOREIGN KEY (`movie_id`) REFERENCES `movies` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '电影分类-标签关联表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of movie_categories_rel
-- ----------------------------

-- ----------------------------
-- Table structure for movies
-- ----------------------------
DROP TABLE IF EXISTS `movies`;
CREATE TABLE `movies`  (
  `id` int NOT NULL,
  `title_cn` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '中文片名',
  `title_en` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '英文片名',
  `banner_image` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '轮播图/横幅图',
  `poster_image` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '海报图',
  `director` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '导演',
  `actors` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '主演列表',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '剧情简介',
  `release_year` int NULL DEFAULT NULL COMMENT '上映年份',
  `avg_rating` decimal(3, 2) NULL DEFAULT 0.00 COMMENT '平均评分，用于快速查找',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '电影表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of movies
-- ----------------------------
INSERT INTO `movies` VALUES (1, '复仇者联盟2', 'Avengers Age of Ultron', '/uploads/banners/1_8470856c.jpg', '/uploads/posters/1_442630d4.jpg', 'Joss Whedon', 'Robert Downey Jr., Chris Evans, Mark Ruffalo, Chris Hemsworth, Scarlett Johansson, Jeremy Renner, James Spader', '当托尼·斯塔克和布鲁斯·班纳试图创造一个和平的AI系统时，却意外制造出拥有自我意识的邪恶机器人奥创，复仇者联盟必须团结一致阻止其毁灭人类的计划。', 2015, 0.00);
INSERT INTO `movies` VALUES (2, '大鱼海棠', 'Big Fish and Begonia', '/uploads/banners/1_08196492.jpg', '/uploads/posters/1_220da3c9.jpg', '梁旋/张春', '季冠霖(配音), 苏尚卿(配音), 许魏洲(配音), 金士杰(配音)', '掌管海棠花生长的少女椿为报恩而努力复活人类男孩鲲的灵魂，在本是天神的湫帮助下，椿为鲲付出巨大的代价，最终完成使命。', 2016, 0.00);
INSERT INTO `movies` VALUES (3, '美国队长3', 'Captain America Civil War', '/uploads/banners/2_22c0bb8b.jpg', '/uploads/posters/2_badea826.jpg', 'Anthony Russo/Joe Russo', 'Chris Evans, Robert Downey Jr., Scarlett Johansson, Sebastian Stan, Anthony Mackie, Daniel Brühl', '因索科维亚事件造成大量平民伤亡，联合国通过《索科维亚协议》要求超级英雄接受政府监管，美国队长与钢铁侠因此产生分歧，复仇者联盟陷入内战。', 2016, 0.00);
INSERT INTO `movies` VALUES (4, '十二生肖', 'Chinese Zodiac', '/uploads/banners/3_0d7ca795.jpg', '/uploads/posters/3_31ee3e8c.jpg', '成龙', '成龙, 权相佑, 廖凡, 姚星彤, 张蓝心', '国际大盗JC受雇于神秘组织，寻找圆明园流失的十二生肖兽首。在冒险过程中，他逐渐意识到文物回归祖国的重要性，最终放弃利益将兽首归还中国。', 2012, 0.00);
INSERT INTO `movies` VALUES (5, '九层妖塔', 'Chronicles of the Ghostly Tribe', '/uploads/banners/4_a5cd3542.jpg', '/uploads/posters/4_3026d84b.jpg', '陆川', '赵又廷, 姚晨, 凤小岳, 李晨, 唐嫣', '1979年昆仑山发现神秘生物骸骨，退伍兵胡八一与考古队深入昆仑山探险，遭遇远古生物和神秘组织，揭开一段关于人类起源的惊天秘密。', 2015, 0.00);
INSERT INTO `movies` VALUES (6, '大圣归来', 'Monkey King: Hero Is Back', '/uploads/banners/5_6ca60a7c.jpg', '/uploads/posters/5_f8963711.jpg', '田晓鹏', '张磊(配音), 林子杰(配音), 吴文伦(配音), 童自荣(配音)', '孙悟空被压五行山五百年后，因江流儿误打误撞解除封印。在与山妖的战斗中，大圣重拾勇气与担当，最终为救江流儿爆发真正力量。', 2015, 0.00);
INSERT INTO `movies` VALUES (7, '栀子花开', 'Forever Young', '/uploads/banners/6_92dc54c0.jpg', '/uploads/posters/6_5a82787d.jpg', '何炅', '张慧雯, 蒋劲夫, 李易峰(客串), 张云龙', '舞蹈系女生言蹊与音乐才子许诺在大学相恋，面临毕业分别时，许诺组建乐队帮助言蹊实现舞蹈梦想，两人在追梦路上相互扶持成长。', 2015, 0.00);
INSERT INTO `movies` VALUES (8, '夏洛特烦恼', 'Goodbye Mr. Loser', '/uploads/banners/7_d3ff8b85.jpg', '/uploads/posters/7_c88f4642.jpg', '闫非/彭大魔', '沈腾, 马丽, 尹正, 艾伦, 王智', '中年男子夏洛在初恋婚礼上醉酒穿越回1997年高中时代，利用未来记忆成为校园红人、创作流行歌曲，却在经历人生巅峰后发现真爱就在身边。', 2015, 0.00);
INSERT INTO `movies` VALUES (9, '钢铁侠1', 'Iron Man', '/uploads/banners/8_198d4951.jpg', '/uploads/posters/8_7a219ec3.jpg', 'Jon Favreau', 'Robert Downey Jr., Gwyneth Paltrow, Terrence Howard, Jeff Bridges', '军火商托尼·斯塔克在阿富汗被恐怖分子绑架，利用简陋材料制造动力装甲逃脱。回国后他关闭军火部门，打造更先进的战甲成为超级英雄钢铁侠。', 2008, 0.00);
INSERT INTO `movies` VALUES (10, '西游降魔篇', 'Journey to the West: Conquering the Demons', '/uploads/banners/9_870cfbcb.jpg', '/uploads/posters/9_2c7f3d6d.jpg', '周星驰/郭子健', '文章, 舒淇, 黄渤, 罗志祥, 陈炳强', '驱魔人玄奘立志成为伟大驱魔师，在降伏猪刚鬣、沙僧过程中结识段小姐。面对强大的河妖，玄奘在段小姐帮助下领悟真爱与慈悲，最终收服孙悟空。', 2013, 0.00);
INSERT INTO `movies` VALUES (11, '西游伏妖篇', 'Journey to the West: The Demons Strike Back', '/uploads/banners/10_618845b9.jpg', '/uploads/posters/10_32bed665.jpg', '徐克', '吴亦凡, 林更新, 姚晨, 林允, 包贝尔', '唐僧与三个心怀鬼胎的徒弟西行取经，途中遭遇白骨精等妖魔。师徒四人各怀心思，在降妖过程中逐渐化解矛盾，最终团结一致共渡难关。', 2017, 0.00);
INSERT INTO `movies` VALUES (12, '爱乐之城', 'La La Land', '/uploads/banners/11_8fab5468.jpg', '/uploads/posters/11_39bf4a0a.jpg', 'Damien Chazelle', 'Ryan Gosling, Emma Stone, John Legend, Rosemarie DeWitt', '爵士钢琴家塞巴斯蒂安与怀揣演员梦的米娅在洛杉矶相遇相恋，两人在追梦路上相互支持又因现实产生分歧，最终各自实现梦想却错过彼此。', 2016, 0.00);
INSERT INTO `movies` VALUES (13, '泰囧', 'Lost In Thailand', '/uploads/banners/12_5a5eba65.jpg', '/uploads/posters/12_73911f92.jpg', '徐峥', '徐峥, 王宝强, 黄渤, 陶虹, 范冰冰', '商业精英徐朗为获取授权书前往泰国，途中遭遇\"超级粉丝\"王宝强，两人结伴同行却屡遭竞争对手高博阻挠，在啼笑皆非的旅途中领悟人生真谛。', 2012, 0.00);
INSERT INTO `movies` VALUES (14, '何以笙箫默', 'My Sunshine', '/uploads/banners/13_2eb09733.jpg', '/uploads/posters/13_256e59e4.jpg', '杨文军/黄斌', '黄晓明, 杨幂, 佟大为, Angelababy, 谢依霖', '法学院才子何以琛与摄影系女生赵默笙校园相恋，因误会分离七年。重逢后两人解开当年心结，在经历种种波折后终于破镜重圆。', 2015, 0.00);
INSERT INTO `movies` VALUES (15, '湄公河行动', 'Operation Mekong', '/uploads/banners/14_a38c1a7a.jpg', '/uploads/posters/14_50c3815b.jpg', '林超贤', '张涵予, 彭于晏, 冯文娟, 陈宝国, 孙淳', '2011年湄公河惨案发生后，中国警方组建特别行动小组深入金三角地区调查真相，与毒枭糯康集团展开生死较量，最终将犯罪分子绳之以法。', 2016, 0.00);
INSERT INTO `movies` VALUES (16, '七月与安生', 'Soulmate', '/uploads/banners/15_35109908.jpg', '/uploads/posters/15_8fd8046e.jpg', '曾国祥', '周冬雨, 马思纯, 李程彬, 李萍', '七月与安生13岁相识成为闺蜜，性格迥异的两人因爱上同一个男孩苏家明产生隔阂。多年后命运交错，两人在友情与爱情中完成自我成长与和解。', 2016, 0.00);
INSERT INTO `movies` VALUES (17, '复仇者联盟', 'The Avengers', '/uploads/banners/16_67e3aa5f.jpg', '/uploads/posters/16_c598d52e.jpg', 'Joss Whedon', 'Robert Downey Jr., Chris Evans, Mark Ruffalo, Chris Hemsworth, Scarlett Johansson, Jeremy Renner, Tom Hiddleston', '神盾局局长尼克·弗瑞集结钢铁侠、美国队长、雷神、绿巨人等超级英雄，共同对抗洛基率领的外星军队入侵纽约，保卫地球安全。', 2012, 0.00);
INSERT INTO `movies` VALUES (18, '后会无期', 'The Continent', '/uploads/banners/17_c2447f5a.jpg', '/uploads/posters/17_91c0db4a.jpg', '韩寒', '冯绍峰, 陈柏霖, 钟汉良, 王珞丹, 袁泉, 陈乔恩', '东极岛青年马浩汉与江河老师因故踏上横跨中国大陆的旅程，在途中结识不同人物，经历友情、爱情与理想的考验，最终各自找到人生方向。', 2014, 0.00);
INSERT INTO `movies` VALUES (19, '寻龙诀', 'Mojin: The Lost Legend', '/uploads/banners/18_a7d6e2bc.jpg', '/uploads/posters/18_214450e8.jpg', '乌尔善', '陈坤, 黄渤, 舒淇, 杨颖, 夏雨, 刘晓庆', '胡八一、王凯旋与Shirley杨为寻找失踪的丁思甜重返草原，深入千年古墓探险，揭开一段关于爱情、背叛与救赎的往事，最终战胜心魔。', 2015, 0.00);
INSERT INTO `movies` VALUES (20, '长城', 'The Great Wall', '/uploads/banners/19_e4f605f2.jpg', '/uploads/posters/19_3f98718a.jpg', '张艺谋', '马特·达蒙, 景甜, 佩德罗·帕斯卡, 刘德华, 林更新', '欧洲雇佣兵威廉·加林为寻找火药来到中国，意外卷入无影禁军与饕餮怪兽的千年战争，在长城上与将士们并肩作战，最终帮助人类战胜怪兽。', 2016, 0.00);
INSERT INTO `movies` VALUES (21, '左耳', 'The Left Ear', '/uploads/banners/20_3f344232.jpg', '/uploads/posters/20_ded9272b.jpg', '苏有朋', '陈都灵, 欧豪, 马思纯, 杨洋, 段博文', '左耳听力受损的少女李珥暗恋许弋，而张扬叛逆的黎吧啦却爱上许弋。四人在青春岁月中经历爱情、背叛与成长，最终学会面对真实的自己。', 2015, 0.00);
INSERT INTO `movies` VALUES (22, '美人鱼', 'The Mermaid', '/uploads/banners/21_e25a2ea3.jpg', '/uploads/posters/21_227e7bb9.jpg', '周星驰', '邓超, 林允, 张雨绮, 罗志祥, 文章', '地产商刘轩为填海开发收购海湾，却不知此地是美人鱼族栖息地。美人鱼珊珊奉命刺杀刘轩，却在相处中产生感情，最终刘轩醒悟保护海洋生态。', 2016, 0.00);
INSERT INTO `movies` VALUES (23, '小时代1', 'Tiny Times 1.0', '/uploads/banners/22_7eb10d69.jpg', '/uploads/posters/22_00e2363a.jpg', '郭敬明', '杨幂, 柯震东, 郭采洁, 郭碧婷, 谢依霖', '上海四位性格各异的女生林萧、顾里、南湘、唐宛如从校园步入社会，在光鲜亮丽的都市生活中经历友情考验、爱情波折与职场挑战。', 2013, 0.00);
INSERT INTO `movies` VALUES (24, '小时代3', 'Tiny Times 3.0', '/uploads/banners/23_6225ea06.jpg', '/uploads/posters/23_70d106bc.jpg', '郭敬明', '杨幂, 柯震东, 郭采洁, 陈学冬, 郭碧婷, 谢依霖', '四位闺蜜步入职场后面临更复杂的人际关系与情感纠葛，顾里家族企业遭遇危机，林萧与简溪感情出现裂痕，友情在现实考验下经历严峻挑战。', 2014, 0.00);
INSERT INTO `movies` VALUES (25, '釜山行', 'Train to Busan', '/uploads/banners/24_7d2b8aa3.jpg', '/uploads/posters/24_e7efcff6.jpg', '延尚昊', '孔刘, 郑裕美, 马东锡, 金秀安, 金义城, 崔宇植', '证券经纪人石宇带女儿秀安乘坐开往釜山的列车，途中遭遇丧尸病毒爆发。乘客们在封闭车厢内为生存而战，石宇在保护女儿过程中完成自我救赎。', 2016, 0.00);
INSERT INTO `movies` VALUES (26, '变形金刚4', 'Transformers: Age of Extinction', '/uploads/banners/25_c08d87b7.jpg', '/uploads/posters/25_346e9da4.jpg', 'Michael Bay', 'Mark Wahlberg, Stanley Tucci, Nicola Peltz, Jack Reynor, Kelsey Grammer', '芝加哥大战四年后，人类开始猎杀残存的变形金刚。机械天才凯德·伊格尔意外发现重伤的擎天柱，在保护汽车人过程中卷入人类与造物主的阴谋。', 2014, 0.00);
INSERT INTO `movies` VALUES (27, '你的名字。', 'Your Name.', '/uploads/banners/26_4c450a06.jpg', '/uploads/posters/26_8c6b3a26.jpg', '新海诚', '神木隆之介(配音), 上白石萌音(配音), 长泽雅美(配音), 成田凌(配音)', '生活在东京的高中生立花泷与深山小镇的女高中生宫水三叶，某天开始在梦中互换身体。两人通过留言交流生活，逐渐产生情感，却发现彼此相隔三年时空。', 2016, 0.00);
INSERT INTO `movies` VALUES (28, '疯狂动物城', 'Zootopia', '/uploads/banners/27_5412cdf1.jpg', '/uploads/posters/27_f040e8e3.jpg', '拜伦·霍华德/瑞奇·摩尔', '金妮弗·古德温(配音), 杰森·贝特曼(配音), 伊德瑞斯·艾尔巴(配音), 夏奇拉(配音)', '兔子警官朱迪·霍普斯成为动物城首位小型哺乳动物警察，与狡猾的狐狸尼克·王尔德合作调查动物失踪案，揭开隐藏在和谐社会下的阴谋与偏见。', 2016, 0.00);

-- ----------------------------
-- Table structure for ratings
-- ----------------------------
DROP TABLE IF EXISTS `ratings`;
CREATE TABLE `ratings`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '关联用户ID',
  `movie_id` int NOT NULL COMMENT '关联电影ID',
  `rating` decimal(3, 1) NOT NULL COMMENT '评分 (1-5分)',
  `comment` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '评论内容',
  `like_count` int NULL DEFAULT 0 COMMENT '评论被点赞数',
  `timestamp` bigint NULL DEFAULT NULL COMMENT '评分时间戳',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `user_id`(`user_id` ASC) USING BTREE,
  INDEX `movie_id`(`movie_id` ASC) USING BTREE,
  CONSTRAINT `ratings_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `ratings_ibfk_2` FOREIGN KEY (`movie_id`) REFERENCES `movies` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1051485 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '评分评论表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of ratings
-- ----------------------------

-- ----------------------------
-- Table structure for recommendations
-- ----------------------------
DROP TABLE IF EXISTS `recommendations`;
CREATE TABLE `recommendations`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '关联用户ID',
  `movie_id` int NOT NULL COMMENT '关联电影ID',
  `score` decimal(5, 4) NOT NULL COMMENT '算法预测的兴趣分',
  `reason` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '\"猜你喜欢\" 或 \"热门推荐\"',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `user_id`(`user_id` ASC) USING BTREE,
  CONSTRAINT `recommendations_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '个性化推荐结果缓存表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of recommendations
-- ----------------------------

-- ----------------------------
-- Table structure for user_histories
-- ----------------------------
DROP TABLE IF EXISTS `user_histories`;
CREATE TABLE `user_histories`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NULL DEFAULT NULL COMMENT '用户id',
  `movie_id` int NULL DEFAULT NULL COMMENT '电影id',
  `behavior_type` enum('browse','click','watch','collect') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT 'watch' COMMENT '行为',
  `stay_time` int NULL DEFAULT 0 COMMENT '停留/观看时间',
  `create_time` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `movie_id`(`movie_id` ASC) USING BTREE,
  INDEX `idx_user_behavior`(`user_id` ASC, `behavior_type` ASC) USING BTREE,
  CONSTRAINT `user_histories_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `user_histories_ibfk_2` FOREIGN KEY (`movie_id`) REFERENCES `movies` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 62 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of user_histories
-- ----------------------------
INSERT INTO `user_histories` VALUES (40, 1, 2, 'browse', 0, '2026-02-03 16:59:15');
INSERT INTO `user_histories` VALUES (41, 1, 2, 'click', 0, '2026-02-03 17:00:02');
INSERT INTO `user_histories` VALUES (42, 1, 2, 'collect', 0, '2026-02-03 17:01:24');
INSERT INTO `user_histories` VALUES (43, 1, 2, 'watch', 0, '2026-02-03 17:01:27');
INSERT INTO `user_histories` VALUES (44, 1, 2, 'browse', 0, '2026-02-03 17:01:50');
INSERT INTO `user_histories` VALUES (45, 1, 2, 'browse', 0, '2026-02-03 17:14:01');
INSERT INTO `user_histories` VALUES (46, 1, 5, 'click', 0, '2026-02-03 17:28:57');
INSERT INTO `user_histories` VALUES (47, 1, 5, 'browse', 0, '2026-02-03 17:28:58');
INSERT INTO `user_histories` VALUES (48, 1, 1, 'click', 0, '2026-02-03 17:29:01');
INSERT INTO `user_histories` VALUES (49, 1, 1, 'browse', 0, '2026-02-03 17:29:01');
INSERT INTO `user_histories` VALUES (50, 1, 2, 'click', 0, '2026-02-03 17:29:36');
INSERT INTO `user_histories` VALUES (51, 1, 2, 'browse', 0, '2026-02-03 17:29:36');
INSERT INTO `user_histories` VALUES (52, 1, 5, 'collect', 0, '2026-02-03 17:29:43');
INSERT INTO `user_histories` VALUES (53, 1, 5, 'click', 0, '2026-02-04 08:00:53');
INSERT INTO `user_histories` VALUES (54, 1, 5, 'browse', 0, '2026-02-04 08:00:53');
INSERT INTO `user_histories` VALUES (55, 1, 3, 'click', 0, '2026-02-04 08:40:00');
INSERT INTO `user_histories` VALUES (56, 1, 3, 'browse', 0, '2026-02-04 08:40:01');
INSERT INTO `user_histories` VALUES (57, 1, 3, 'browse', 0, '2026-02-04 08:49:26');
INSERT INTO `user_histories` VALUES (58, 1, 2, 'click', 0, '2026-02-04 09:00:15');
INSERT INTO `user_histories` VALUES (59, 1, 2, 'browse', 0, '2026-02-04 09:00:16');
INSERT INTO `user_histories` VALUES (60, 1, 16, 'click', 0, '2026-02-04 09:00:18');
INSERT INTO `user_histories` VALUES (61, 1, 16, 'browse', 0, '2026-02-04 09:00:18');

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '用户名/账号',
  `password` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '密码',
  `avatar` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '头像 url',
  `is_admin` tinyint(1) NULL DEFAULT NULL COMMENT '是否为管理员',
  `is_active` tinyint(1) NULL DEFAULT NULL COMMENT '账号是否激活',
  `create_time` datetime NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `username`(`username` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 5 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '用户表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of users
-- ----------------------------
INSERT INTO `users` VALUES (1, 'admin', '$2b$12$jksczeDefjXUY.cfydjsUePdnfPIuSCXCuXYPfpQ2LMxNFotCYAy.', '/uploads/avatars/avatar_1_7d087e27.jpg?t=1770193662', 1, 1, '2026-02-03 17:16:04');
INSERT INTO `users` VALUES (2, 'user', '$2b$12$VCXr7Ta.xpgB2Eejduy0.ewwXybFbcL7qQAoUfVpXGuHkHhfkCFI2', NULL, 0, 1, '2026-02-03 17:16:19');

SET FOREIGN_KEY_CHECKS = 1;
