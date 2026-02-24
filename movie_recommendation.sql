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

 Date: 21/02/2026 14:37:39
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for comment_likes
-- ----------------------------
DROP TABLE IF EXISTS `comment_likes`;
CREATE TABLE `comment_likes`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `rating_id` int NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `_user_comment_unique`(`user_id` ASC, `rating_id` ASC) USING BTREE,
  INDEX `ix_comment_likes_rating_id`(`rating_id` ASC) USING BTREE,
  INDEX `ix_comment_likes_user_id`(`user_id` ASC) USING BTREE,
  CONSTRAINT `comment_likes_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `comment_likes_ibfk_2` FOREIGN KEY (`rating_id`) REFERENCES `ratings` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 17 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of comment_likes
-- ----------------------------
INSERT INTO `comment_likes` VALUES (15, 27, 10021);
INSERT INTO `comment_likes` VALUES (16, 27, 10022);
INSERT INTO `comment_likes` VALUES (4, 27, 10023);

-- ----------------------------
-- Table structure for movies
-- ----------------------------
DROP TABLE IF EXISTS `movies`;
CREATE TABLE `movies`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `title_cn` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '中文片名',
  `title_en` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '英文片名',
  `poster_image` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '海报图（窄高型）- 用于电影卡片封面',
  `banner_image` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '轮播图/横幅图（扁长型）- 用于首页轮播',
  `director` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '导演',
  `writer` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '编剧',
  `actors` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '主演列表',
  `language` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '语言',
  `genres` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '电影类型',
  `release_year` int NULL DEFAULT NULL COMMENT '上映年份',
  `country` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '制片国家/地区',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '剧情简介',
  `duration` int NULL DEFAULT NULL COMMENT '片长（分钟）',
  `rating` json NULL COMMENT '评分数据（JSON格式，包含平均评分、评分次数、各星级百分比）',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 27 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of movies
-- ----------------------------
INSERT INTO `movies` VALUES (2, '大鱼海棠', 'Big Fish and Begonia', '/uploads/posters/1_220da3c9.jpg', '/uploads/banners/1_08196492.jpg', '梁旋 / 张春', '梁旋', '季冠霖 / 苏尚卿 / 许魏洲 / 金士杰 / 杨婷 / 潘淑兰 / 九儿 / 王德顺 / 张媛媛 / 薛立方 / 姜广涛 / 张杰 / 马正阳 / 宝木中阳 / 刘校妤', '汉语普通话', '剧情 / 动画 / 奇幻', 2016, '中国大陆', '掌管海棠花生长的少女椿为报恩而努力复活人类男孩鲲的灵魂，在本是天神的湫帮助下，椿为鲲付出巨大的代价，最终完成使命。', 105, '{\"rating_count\": 83692, \"average_rating\": 3.26, \"rating_1_percent\": 11.04, \"rating_2_percent\": 14.99, \"rating_3_percent\": 30.8, \"rating_4_percent\": 22.95, \"rating_5_percent\": 20.23}');
INSERT INTO `movies` VALUES (4, '十二生肖', 'Chinese Zodiac', '/uploads/posters/3_31ee3e8c.jpg', '/uploads/banners/3_0d7ca795.jpg', '成龙', '成龙 / 唐季礼 / 邓景生 / 陈勋奇', '成龙 / 权相佑 / 廖凡 / 姚星彤 / 张蓝心 / 白露娜 / 刘承俊 / 吴彦祖 / 舒淇 / 李宗盛 / 陈柏霖 / 卢惠光 / 耿长军 / 白冰 / 林鹏', '英语 / 汉语普通话 / 粤语 / 法语 / 西班牙语', '喜剧 / 动作 / 冒险', 2012, '中国大陆 / 中国香港', '国际大盗JC受雇于神秘组织，寻找圆明园流失的十二生肖兽首。在冒险过程中，他逐渐意识到文物回归祖国的重要性，最终放弃利益将兽首归还中国。', 122, '{\"rating_count\": 46233, \"average_rating\": 3.47, \"rating_1_percent\": 3.59, \"rating_2_percent\": 10.01, \"rating_3_percent\": 37.02, \"rating_4_percent\": 34.17, \"rating_5_percent\": 15.21}');
INSERT INTO `movies` VALUES (5, '九层妖塔', 'Chronicles of the Ghostly Tribe', '/uploads/posters/4_3026d84b.jpg', '/uploads/banners/4_a5cd3542.jpg', '陆川', '陆川 / 天下霸唱', '赵又廷 / 姚晨 / 凤小岳 / 李晨 / 唐嫣 / 冯粒 / 李光洁 / 王庆祥 / 吴军 / 王德顺', '汉语普通话', '动作 / 惊悚 / 冒险', 2015, '中国大陆', '1979年昆仑山发现神秘生物骸骨，退伍兵胡八一与考古队深入昆仑山探险，遭遇远古生物和神秘组织，揭开一段关于人类起源的惊天秘密。', 115, '{\"rating_count\": 44366, \"average_rating\": 2.35, \"rating_1_percent\": 36.23, \"rating_2_percent\": 24.98, \"rating_3_percent\": 17.27, \"rating_4_percent\": 10.31, \"rating_5_percent\": 11.22}');
INSERT INTO `movies` VALUES (6, '大圣归来', 'Monkey King: Hero Is Back', '/uploads/posters/5_f8963711.jpg', '/uploads/banners/5_6ca60a7c.jpg', '田晓鹏', '田晓鹏 / 刘虎 / 米粒 / 金冉 / 金成', '张磊 / 林子杰 / 吴文伦 / 童自荣 / 刘九容 / 吴迪 / 刘北辰 / 赵乾景 / 周帅', '汉语普通话', '剧情 / 动画 / 奇幻', 2015, '中国大陆', '孙悟空被压五行山五百年后，因江流儿误打误撞解除封印。在与山妖的战斗中，大圣重拾勇气与担当，最终为救江流儿爆发真正力量。', 89, '{\"rating_count\": 133393, \"average_rating\": 4.27, \"rating_1_percent\": 1.8, \"rating_2_percent\": 2.59, \"rating_3_percent\": 13.69, \"rating_4_percent\": 31.03, \"rating_5_percent\": 50.9}');
INSERT INTO `movies` VALUES (7, '栀子花开', 'Forever Young', '/uploads/posters/6_5a82787d.jpg', '/uploads/banners/6_92dc54c0.jpg', '何炅', '傲立 / 南罗 / 龚佳 / 杨啸', '李易峰 / 张慧雯 / 蒋劲夫 / 魏大勋 / 杜天皓 / 张予曦 / 李心艾 / 宋轶 / 张云龙 / 柴格 / 王佑硕 / 李玟 / 陈羽凡 / 胡海泉 / 尼查坤·抔勒威查固 / 李晟 / 李佳航 / 刘昊然 / 扈忠汉 / 李偲菘 / 李伟菘 / 陈思成 / 安淇尔 / 秦沛 / 陈伟强 / 杨杰 / 谢娜 / 何炅', '汉语普通话', '爱情', 2015, '中国大陆', '舞蹈系女生言蹊与音乐才子许诺在大学相恋，面临毕业分别时，许诺组建乐队帮助言蹊实现舞蹈梦想，两人在追梦路上相互扶持成长。', 107, '{\"rating_count\": 30475, \"average_rating\": 2.42, \"rating_1_percent\": 43.11, \"rating_2_percent\": 17.77, \"rating_3_percent\": 12.29, \"rating_4_percent\": 7.33, \"rating_5_percent\": 19.51}');
INSERT INTO `movies` VALUES (8, '夏洛特烦恼', 'Goodbye Mr. Loser', '/uploads/posters/7_c88f4642.jpg', '/uploads/banners/7_d3ff8b85.jpg', '闫非 / 彭大魔', '闫非 / 彭大魔', '沈腾 / 马丽 / 尹正 / 艾伦 / 王智 / 田雨 / 宋阳 / 常远 / 李萍 / 李立群 / 张一鸣 / 马小茜 / 赵震 / 董良瑜 / 刘坤 / 黄才伦 / 陈昊明 / 陆林洁 / 王成思 / 刘金 / 刘立东 / 杨欢 / 宁幻秋 / 温森 / 陶柏 / 许猛 / 嫣红 / 刘叶舟 / 王硕 / 马驰 / 周展翅 / 周华安 / 顾佳欣 / 易波 / 一戈 / 姜田丰 / 郭恩强 / 常世奎 / 于健 / 王琦 / 赵雪 / 陶亮 / 黄杨 / 陆羊 / 王军 / 刘子凡 / 刘笑竹 / 卢莹 / 张广洁 / 方菲菲 / 许登雨 / 朱波 / 肖扬 / 魏翔 / 江夏 / 吴江 / 张辰 / 王野 / 贾悦明 / 王翡 / 简姗姗 / 申琴子 / 尹星人 / 桂百惠 / 管亚鑫 / 彭泽言 / 王思浩 / 关鹏 / 桂琛 / 朱磊 / 徐贤任 / 田川 / 李哲 / 冯满', '汉语普通话', '喜剧 / 爱情', 2015, '中国大陆', '中年男子夏洛在初恋婚礼上醉酒穿越回1997年高中时代，利用未来记忆成为校园红人、创作流行歌曲，却在经历人生巅峰后发现真爱就在身边。', 104, '{\"rating_count\": 109162, \"average_rating\": 3.76, \"rating_1_percent\": 5.76, \"rating_2_percent\": 7.76, \"rating_3_percent\": 22.64, \"rating_4_percent\": 31.93, \"rating_5_percent\": 31.9}');
INSERT INTO `movies` VALUES (10, '西游降魔篇', 'Journey to the West: Conquering the Demons', '/uploads/posters/9_2c7f3d6d.jpg', '/uploads/banners/9_870cfbcb.jpg', '周星驰 / 郭子健', '周星驰 / 郭子健 / 霍昕 / 王芸 / 冯志强 / 卢正雨 / 李尚正 / 江玉仪', '文章 / 舒淇 / 黄渤 / 罗志祥 / 李尚正 / 陈炳强 / 赵志凌 / 周秀娜 / 杨迪 / 释彦能 / 冯勉恒 / 谢晶晶 / 何文辉 / 唐艺昕 / 卢正雨 / 张煜雯 / 葛行于 / 张超理 / 程思寒', '汉语普通话 / 粤语', '喜剧 / 奇幻 / 冒险', 2013, '中国大陆 / 中国香港', '驱魔人玄奘立志成为伟大驱魔师，在降伏猪刚鬣、沙僧过程中结识段小姐。面对强大的河妖，玄奘在段小姐帮助下领悟真爱与慈悲，最终收服孙悟空。', 110, '{\"rating_count\": 79962, \"average_rating\": 3.53, \"rating_1_percent\": 4.23, \"rating_2_percent\": 9.2, \"rating_3_percent\": 32.33, \"rating_4_percent\": 37.49, \"rating_5_percent\": 16.75}');
INSERT INTO `movies` VALUES (11, '西游伏妖篇', 'Journey to the West: The Demons Strike Back', '/uploads/posters/10_32bed665.jpg', '/uploads/banners/10_618845b9.jpg', '徐克', '周星驰 / 李思臻 / 徐克', '吴亦凡 / 林更新 / 姚晨 / 林允 / 包贝尔 / 巴特尔 / 杨一威 / 大鹏 / 王丽坤 / 汪铎 / 张美娥', '汉语普通话', '喜剧 / 动作 / 奇幻 / 古装', 2017, '中国大陆 / 中国香港', '唐僧与三个心怀鬼胎的徒弟西行取经，途中遭遇白骨精等妖魔。师徒四人各怀心思，在降妖过程中逐渐化解矛盾，最终团结一致共渡难关。', 108, '{\"rating_count\": 91452, \"average_rating\": 3.07, \"rating_1_percent\": 17.44, \"rating_2_percent\": 17.82, \"rating_3_percent\": 25.64, \"rating_4_percent\": 18.62, \"rating_5_percent\": 20.48}');
INSERT INTO `movies` VALUES (13, '泰囧', 'Lost In Thailand', '/uploads/posters/12_73911f92.jpg', '/uploads/banners/12_5a5eba65.jpg', '徐峥', '徐峥 / 丁丁 / 束焕', '徐峥 / 王宝强 / 黄渤 / 陶虹 / 谢楠 / 范冰冰', '汉语普通话 / 英语 / 泰语', '喜剧', 2012, '中国大陆', '商业精英徐朗为获取授权书前往泰国，途中遭遇\"超级粉丝\"王宝强，两人结伴同行却屡遭竞争对手高博阻挠，在啼笑皆非的旅途中领悟人生真谛。', 105, '{\"rating_count\": 85677, \"average_rating\": 3.77, \"rating_1_percent\": 2.32, \"rating_2_percent\": 5.51, \"rating_3_percent\": 28.78, \"rating_4_percent\": 39.68, \"rating_5_percent\": 23.71}');
INSERT INTO `movies` VALUES (14, '何以笙箫默', 'My Sunshine', '/uploads/posters/13_256e59e4.jpg', '/uploads/banners/13_2eb09733.jpg', '杨文军 / 黄斌', '莫菲勒 / 顾漫', '黄晓明 / 杨幂 / 佟大为 / 杨颖 / 谢依霖 / 黄子韬 / 陈冲 / 何穗 / 马苏 / 华少 / 曾志伟 / 姚安濂 / 孙艺洲 / 孔连顺 / 沈泰 / 刘天佐', '汉语普通话', '爱情', 2015, '中国大陆', '法学院才子何以琛与摄影系女生赵默笙校园相恋，因误会分离七年。重逢后两人解开当年心结，在经历种种波折后终于破镜重圆。', 107, '{\"rating_count\": 26797, \"average_rating\": 1.82, \"rating_1_percent\": 56.87, \"rating_2_percent\": 19.86, \"rating_3_percent\": 13.09, \"rating_4_percent\": 4.84, \"rating_5_percent\": 5.33}');
INSERT INTO `movies` VALUES (15, '湄公河行动', 'Operation Mekong', '/uploads/posters/14_50c3815b.jpg', '/uploads/banners/14_a38c1a7a.jpg', '林超贤', '林超贤 / 朱镜祺 / 刘小群 / 谭惠贞 / 林明杰', '张涵予 / 彭于晏 / 孙淳 / 陈宝国 / 冯文娟 / 刘显达 / 赵健 / 吴旭东 / 吴嘉龙 / 卢惠光 / 柏华力·莫高彼斯彻 / 维他亚·潘斯林加姆 / 战立国 / 石占杰 / 伍麟凯 / 魏蔓 / 李佳璇 / 郝文婷 / 王笑龙 / 任蕊', '汉语普通话 / 粤语 / 泰语 / 缅甸语 / 英语', '剧情 / 动作 / 犯罪', 2016, '中国大陆 / 中国香港', '2011年湄公河惨案发生后，中国警方组建特别行动小组深入金三角地区调查真相，与毒枭糯康集团展开生死较量，最终将犯罪分子绳之以法。', 124, '{\"rating_count\": 35093, \"average_rating\": 3.97, \"rating_1_percent\": 1.38, \"rating_2_percent\": 4.04, \"rating_3_percent\": 21.73, \"rating_4_percent\": 42.08, \"rating_5_percent\": 30.76}');
INSERT INTO `movies` VALUES (16, '七月与安生', 'Soulmate', '/uploads/posters/15_8fd8046e.jpg', '/uploads/banners/15_35109908.jpg', '曾国祥', '林咏琛 / 李媛 / 许伊萌 / 吴楠', '周冬雨 / 马思纯 / 李程彬 / 李萍 / 蔡纲 / 蒙亭宜 / 沙全泽 / 姚欣言 / 李昊芳 / 蒋亭轩', '汉语普通话', '剧情 / 爱情', 2016, '中国大陆 / 中国香港', '七月与安生13岁相识成为闺蜜，性格迥异的两人因爱上同一个男孩苏家明产生隔阂。多年后命运交错，两人在友情与爱情中完成自我成长与和解。', 109, '{\"rating_count\": 68359, \"average_rating\": 3.86, \"rating_1_percent\": 1.67, \"rating_2_percent\": 3.99, \"rating_3_percent\": 23.38, \"rating_4_percent\": 48.3, \"rating_5_percent\": 22.66}');
INSERT INTO `movies` VALUES (18, '后会无期', 'The Continent', '/uploads/posters/17_91c0db4a.jpg', '/uploads/banners/17_c2447f5a.jpg', '韩寒', '韩寒', '冯绍峰 / 陈柏霖 / 钟汉良 / 王珞丹 / 袁泉 / 陈乔恩 / 贾樟柯 / 白客 / 孔连顺 / 高华阳', '汉语普通话 / 手语 / 粤语', '剧情', 2014, '中国大陆', '东极岛青年马浩汉与江河老师因故踏上横跨中国大陆的旅程，在途中结识不同人物，经历友情、爱情与理想的考验，最终各自找到人生方向。', 104, '{\"rating_count\": 120200, \"average_rating\": 3.68, \"rating_1_percent\": 5.24, \"rating_2_percent\": 8.17, \"rating_3_percent\": 27.19, \"rating_4_percent\": 32.22, \"rating_5_percent\": 27.18}');
INSERT INTO `movies` VALUES (19, '寻龙诀', 'Mojin: The Lost Legend', '/uploads/posters/18_214450e8.jpg', '/uploads/banners/18_a7d6e2bc.jpg', '乌尔善', '张家鲁 / 天下霸唱', '陈坤 / 黄渤 / 舒淇 / 杨颖 / 夏雨 / 刘晓庆 / 颜卓灵 / 曹操 / 张东 / 黄西 / 僧格仁钦', '汉语普通话 / 英语 / 蒙古语 / 日语', '剧情 / 动作 / 奇幻 / 冒险', 2015, '中国大陆 / 中国香港', '胡八一、王凯旋与Shirley杨为寻找失踪的丁思甜重返草原，深入千年古墓探险，揭开一段关于爱情、背叛与救赎的往事，最终战胜心魔。', 125, '{\"rating_count\": 113687, \"average_rating\": 3.9, \"rating_1_percent\": 2.37, \"rating_2_percent\": 4.87, \"rating_3_percent\": 22.14, \"rating_4_percent\": 41.82, \"rating_5_percent\": 28.8}');
INSERT INTO `movies` VALUES (20, '长城', 'The Great Wall', '/uploads/posters/19_3f98718a.jpg', '/uploads/banners/19_e4f605f2.jpg', '张艺谋', '卡洛·伯纳德 / 道格·米洛 / 托尼·吉尔罗伊 / 马克斯·布鲁克斯 / 爱德华·兹威克 / 马歇尔·赫斯科维兹', '马特·达蒙 / 景甜 / 佩德罗·帕斯卡 / 刘德华 / 威廉·达福 / 张涵予 / 鹿晗 / 彭于晏 / 林更新 / 郑恺 / 黄轩 / 陈学冬 / 王俊凯 / 余心恬 / 刘恩佳 / 李亨 / 李京沐 / 纽曼·阿卡 / 约翰尼·希科 / 皮鲁·埃斯贝克 / 李彦', '英语 / 汉语普通话', '动作 / 奇幻 / 冒险', 2016, '中国大陆 / 美国', '欧洲雇佣兵威廉·加林为寻找火药来到中国，意外卷入无影禁军与饕餮怪兽的千年战争，在长城上与将士们并肩作战，最终帮助人类战胜怪兽。', 104, '{\"rating_count\": 83173, \"average_rating\": 3.13, \"rating_1_percent\": 23.88, \"rating_2_percent\": 11.47, \"rating_3_percent\": 18.33, \"rating_4_percent\": 20.53, \"rating_5_percent\": 25.79}');
INSERT INTO `movies` VALUES (21, '左耳', 'The Left Ear', '/uploads/posters/20_ded9272b.jpg', '/uploads/banners/20_3f344232.jpg', '苏有朋', '饶雪漫', '陈都灵 / 欧豪 / 杨洋 / 马思纯 / 段博文 / 胡夏 / 关晓彤 / 包文婧 / 蒋雯丽 / 成泰燊 / 谢娜 / 樊玲', '汉语普通话', '剧情 / 爱情', 2015, '中国大陆', '左耳听力受损的少女李珥暗恋许弋，而张扬叛逆的黎吧啦却爱上许弋。四人在青春岁月中经历爱情、背叛与成长，最终学会面对真实的自己。', 117, '{\"rating_count\": 39802, \"average_rating\": 2.78, \"rating_1_percent\": 17.92, \"rating_2_percent\": 22.84, \"rating_3_percent\": 32.89, \"rating_4_percent\": 16.29, \"rating_5_percent\": 10.07}');
INSERT INTO `movies` VALUES (22, '美人鱼', 'The Mermaid', '/uploads/posters/21_227e7bb9.jpg', '/uploads/banners/21_e25a2ea3.jpg', '周星驰', '周星驰 / 李思臻 / 何妙祺 / 卢正雨 / 冯志强 / 陈庆嘉 / 江玉仪 / 曾瑾昌', '邓超 / 罗志祥 / 张雨绮 / 林允 / 徐克 / 吴亦凡 / 李尚正 / 卢正雨 / 白客 / 孔连顺 / 田启文 / 文章 / 杨能 / 张美娥 / 李叶青 / 林子聪 / 赵志凌 / 郑冀峰 / 钱国伟 / 范淑珍 / 艾文·科蒂克 / 松冈李那 / 徐轸轸 / 夏尉喻 / 皮埃尔·布迪厄 / 孙嘉灵 / 许雅婷 / 赵靖伊 / 付骏福 / 虞嘉娜 / 宁小花 / 易志乐 / 孙乐天', '汉语普通话 / 英语 / 日语', '喜剧 / 爱情 / 奇幻', 2016, '中国大陆 / 中国香港', '地产商刘轩为填海开发收购海湾，却不知此地是美人鱼族栖息地。美人鱼珊珊奉命刺杀刘轩，却在相处中产生感情，最终刘轩醒悟保护海洋生态。', 93, '{\"rating_count\": 73882, \"average_rating\": 3.38, \"rating_1_percent\": 5.9, \"rating_2_percent\": 12.12, \"rating_3_percent\": 35.46, \"rating_4_percent\": 31.14, \"rating_5_percent\": 15.38}');
INSERT INTO `movies` VALUES (23, '小时代1', 'Tiny Times 1.0', '/uploads/posters/22_00e2363a.jpg', '/uploads/banners/22_7eb10d69.jpg', '郭敬明', '郭敬明', '杨幂 / 柯震东 / 郭采洁 / 郭碧婷 / 谢依霖 / 凤小岳 / 李悦铭 / 陈学冬 / 姜潮 / 杜天皓 / 商侃 / 王琳 / 丁巧唯', '汉语普通话', '剧情 / 喜剧 / 爱情', 2013, '中国大陆 / 中国台湾', '上海四位性格各异的女生林萧、顾里、南湘、唐宛如从校园步入社会，在光鲜亮丽的都市生活中经历友情考验、爱情波折与职场挑战。', 116, '{\"rating_count\": 88903, \"average_rating\": 2.34, \"rating_1_percent\": 37.27, \"rating_2_percent\": 19.96, \"rating_3_percent\": 23.57, \"rating_4_percent\": 9.76, \"rating_5_percent\": 9.44}');
INSERT INTO `movies` VALUES (24, '小时代3', 'Tiny Times 3.0', '/uploads/posters/23_70d106bc.jpg', '/uploads/banners/23_6225ea06.jpg', '郭敬明', '郭敬明', '杨幂 / 柯震东 / 郭采洁 / 陈学冬 / 郭碧婷 / 谢依霖 / 李贤宰 / 锦荣 / 任言恺 / 王琳 / 姜潮 / 商侃 / 杜天皓', '汉语普通话 / 英语', '剧情 / 喜剧 / 爱情', 2014, '中国大陆 / 中国台湾', '四位闺蜜步入职场后面临更复杂的人际关系与情感纠葛，顾里家族企业遭遇危机，林萧与简溪感情出现裂痕，友情在现实考验下经历严峻挑战。', 126, '{\"rating_count\": 41152, \"average_rating\": 2.16, \"rating_1_percent\": 45.17, \"rating_2_percent\": 19.88, \"rating_3_percent\": 18.43, \"rating_4_percent\": 6.84, \"rating_5_percent\": 9.67}');
INSERT INTO `movies` VALUES (26, '变形金刚4', 'Transformers: Age of Extinction', '/uploads/posters/25_346e9da4.jpg', '/uploads/banners/25_c08d87b7.jpg', '迈克尔·贝', '伊伦·克鲁格', '马克·沃尔伯格 / 斯坦利·图齐 / 凯尔塞·格拉玛 / 妮可拉·佩尔茨 / 杰克·莱诺 / 提图斯·维里沃 / 索菲娅·迈尔斯 / 李冰冰 / T·J·米勒 / 詹姆斯·巴克曼 / 托马斯·列农 / 查尔斯·帕内尔 / 埃里卡·方婷 / 迈克尔·柯林斯 / 韩庚 / 邹市明 / 理查德·雷西尔 / 帕特里克·布利斯托夫 / 克利奥·金 / 卡尔文·维莫 / 格伦·基奥 / 大卫·米德桑德 / 卡西姆·加赖贝 / 安德烈亚斯·贝克特 / 亚历山大·里布 / 贾米森·哈塞 / 德鲁·韦克斯 / 梅勒妮·斯贝克特 / 阿比盖尔·克莱恩 / 维多利亚·萨默 / 林柏宏 / 凯文·柯威斯 / 亚当·拜利奥 / 米卡尔·威戈 / 肯尼·谢尔德 / 凯文·肯特 / 王敏德 / 叶景文 / 吕良伟 / 赵茜 / 巫刚 / 纪培慧 / 彼得·库伦 / 弗兰克·维尔克 / 约翰·古德曼 / 渡边谦 / 罗伯特·福克沃斯 / 约翰·迪·马吉欧 / 马克·瑞安 / 雷诺·维尔森 / 艾瑞克·鲍扎 / 迈克尔·贝 / 夏奈尔·塞拉亚 / 雷内·多曼兹 / 吉丽 / 达里尔·约翰斯 / 黛米卡扎尼斯 / 金', '英语 / 汉语普通话', '动作 / 科幻 / 冒险', 2014, '美国 / 中国大陆 / 中国香港', '芝加哥大战四年后，人类开始猎杀残存的变形金刚。机械天才凯德·伊格尔意外发现重伤的擎天柱，在保护汽车人过程中卷入人类与造物主的阴谋。', 166, '{\"rating_count\": 58746, \"average_rating\": 3.26, \"rating_1_percent\": 6.29, \"rating_2_percent\": 14.85, \"rating_3_percent\": 39.28, \"rating_4_percent\": 26.1, \"rating_5_percent\": 13.48}');

-- ----------------------------
-- Table structure for ratings
-- ----------------------------
DROP TABLE IF EXISTS `ratings`;
CREATE TABLE `ratings`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户id',
  `movie_id` int NOT NULL COMMENT '电影id',
  `rating` float NOT NULL COMMENT '评分',
  `comment` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '评论',
  `like_count` int NOT NULL COMMENT '点赞数',
  `timestamp` bigint NULL DEFAULT NULL COMMENT '时间戳',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `ix_ratings_movie_id`(`movie_id` ASC) USING BTREE,
  INDEX `ix_ratings_user_id`(`user_id` ASC) USING BTREE,
  CONSTRAINT `ratings_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `ratings_ibfk_2` FOREIGN KEY (`movie_id`) REFERENCES `movies` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 10025 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of ratings
-- ----------------------------
INSERT INTO `ratings` VALUES (10015, 27, 2, 5, '好看！', 0, 1771591677);
INSERT INTO `ratings` VALUES (10016, 27, 2, 4, '我看过~', 0, 1771594987);
INSERT INTO `ratings` VALUES (10017, 27, 8, 5, '', 0, 1771595552);
INSERT INTO `ratings` VALUES (10018, 27, 6, 5, '超级期待🤩', 0, 1771599907);
INSERT INTO `ratings` VALUES (10021, 27, 4, 5, '成龙大哥的电影无脑追！', 1, 1771600581);
INSERT INTO `ratings` VALUES (10022, 27, 4, 5, '成龙大哥的电影无脑追！', 1, 1771600581);
INSERT INTO `ratings` VALUES (10023, 27, 4, 1, '成龙老了，打斗效果很差👎', 1, 1771600698);
INSERT INTO `ratings` VALUES (10024, 27, 4, 5, '', 0, 1771604287);

-- ----------------------------
-- Table structure for recommendations
-- ----------------------------
DROP TABLE IF EXISTS `recommendations`;
CREATE TABLE `recommendations`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户id',
  `movie_id` int NOT NULL COMMENT '电影id',
  `predicted_score` float NULL DEFAULT NULL COMMENT '预测评分',
  `reason` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '推荐理由：热门推荐、每日推荐',
  `update_time` datetime NOT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_user_movie`(`user_id` ASC, `movie_id` ASC) USING BTREE,
  INDEX `movie_id`(`movie_id` ASC) USING BTREE,
  INDEX `ix_recommendations_user_id`(`user_id` ASC) USING BTREE,
  CONSTRAINT `recommendations_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `recommendations_ibfk_2` FOREIGN KEY (`movie_id`) REFERENCES `movies` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1021 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of recommendations
-- ----------------------------
INSERT INTO `recommendations` VALUES (1, 1, 10, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (2, 1, 15, 4.12, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (3, 1, 6, 4.09, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (4, 1, 13, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (5, 1, 19, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (6, 1, 16, 3.79, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (7, 1, 8, 3.78, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (8, 1, 22, 3.61, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (9, 1, 2, 3.31, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (10, 1, 4, 3.26, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (11, 27, 20, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (12, 27, 10, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (13, 27, 18, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (14, 27, 16, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (15, 27, 23, 4.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (16, 27, 26, 4.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (17, 27, 13, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (18, 27, 22, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (19, 27, 15, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (20, 27, 11, 3.41, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (21, 239, 10, 4.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (22, 239, 13, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (23, 239, 15, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (24, 239, 19, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (25, 239, 6, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (26, 239, 16, 3.55, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (27, 239, 2, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (28, 239, 22, 2.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (29, 239, 20, 2.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (30, 239, 4, 2.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (31, 623, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (32, 623, 26, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (33, 623, 20, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (34, 623, 6, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (35, 623, 4, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (36, 623, 13, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (37, 623, 18, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (38, 623, 10, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (39, 623, 19, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (40, 623, 11, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (41, 817, 10, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (42, 817, 6, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (43, 817, 20, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (44, 817, 16, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (45, 817, 15, 4.55, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (46, 817, 13, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (47, 817, 4, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (48, 817, 18, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (49, 817, 2, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (50, 817, 24, 3.9, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (51, 899, 19, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (52, 899, 6, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (53, 899, 8, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (54, 899, 11, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (55, 899, 10, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (56, 899, 20, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (57, 899, 13, 3.37, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (58, 899, 18, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (59, 899, 26, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (60, 899, 4, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (61, 916, 16, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (62, 916, 7, 4.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (63, 916, 2, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (64, 916, 19, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (65, 916, 13, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (66, 916, 4, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (67, 916, 5, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (68, 916, 24, 3.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (69, 916, 8, 3.55, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (70, 916, 22, 3.33, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (71, 922, 20, 4.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (72, 922, 26, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (73, 922, 15, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (74, 922, 24, 3.88, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (75, 922, 8, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (76, 922, 13, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (77, 922, 6, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (78, 922, 16, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (79, 922, 19, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (80, 922, 2, 2.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (81, 964, 22, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (82, 964, 19, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (83, 964, 15, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (84, 964, 6, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (85, 964, 13, 3.66, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (86, 964, 10, 3.52, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (87, 964, 18, 3.4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (88, 964, 16, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (89, 964, 8, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (90, 964, 21, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (91, 1303, 22, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (92, 1303, 2, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (93, 1303, 20, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (94, 1303, 18, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (95, 1303, 8, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (96, 1303, 15, 3.49, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (97, 1303, 10, 3.44, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (98, 1303, 16, 3.33, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (99, 1303, 19, 3.32, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (100, 1303, 6, 3.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (101, 1445, 20, 4.88, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (102, 1445, 8, 4.87, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (103, 1445, 18, 4.85, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (104, 1445, 16, 4.84, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (105, 1445, 13, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (106, 1445, 2, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (107, 1445, 15, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (108, 1445, 19, 3.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (109, 1445, 21, 2.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (110, 1445, 4, 2.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (111, 1557, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (112, 1557, 22, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (113, 1557, 20, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (114, 1557, 6, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (115, 1557, 4, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (116, 1557, 11, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (117, 1557, 19, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (118, 1557, 2, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (119, 1557, 16, 3.72, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (120, 1557, 26, 3.65, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (121, 1708, 6, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (122, 1708, 19, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (123, 1708, 2, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (124, 1708, 13, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (125, 1708, 16, 4.36, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (126, 1708, 4, 4.12, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (127, 1708, 11, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (128, 1708, 5, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (129, 1708, 8, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (130, 1708, 15, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (131, 1947, 20, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (132, 1947, 19, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (133, 1947, 18, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (134, 1947, 15, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (135, 1947, 6, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (136, 1947, 4, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (137, 1947, 16, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (138, 1947, 10, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (139, 1947, 13, 3.68, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (140, 1947, 21, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (141, 1979, 20, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (142, 1979, 2, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (143, 1979, 10, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (144, 1979, 13, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (145, 1979, 19, 3.73, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (146, 1979, 16, 3.49, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (147, 1979, 15, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (148, 1979, 6, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (149, 1979, 26, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (150, 1979, 4, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (151, 1990, 15, 4.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (152, 1990, 13, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (153, 1990, 6, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (154, 1990, 8, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (155, 1990, 20, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (156, 1990, 16, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (157, 1990, 19, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (158, 1990, 10, 3.5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (159, 1990, 2, 3.09, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (160, 1990, 26, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (161, 2091, 11, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (162, 2091, 20, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (163, 2091, 6, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (164, 2091, 19, 3.42, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (165, 2091, 18, 3.31, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (166, 2091, 16, 3.28, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (167, 2091, 22, 3.16, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (168, 2091, 5, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (169, 2091, 23, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (170, 2091, 8, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (171, 2122, 20, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (172, 2122, 8, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (173, 2122, 2, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (174, 2122, 16, 4.9, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (175, 2122, 13, 4.21, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (176, 2122, 26, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (177, 2122, 6, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (178, 2122, 4, 3.9, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (179, 2122, 10, 3.36, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (180, 2122, 19, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (181, 2324, 6, 4.85, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (182, 2324, 16, 4.81, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (183, 2324, 15, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (184, 2324, 21, 3.9, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (185, 2324, 20, 3.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (186, 2324, 19, 3.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (187, 2324, 18, 3.5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (188, 2324, 10, 3.4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (189, 2324, 22, 3.2, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (190, 2324, 26, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (191, 2353, 15, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (192, 2353, 6, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (193, 2353, 19, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (194, 2353, 11, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (195, 2353, 16, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (196, 2353, 23, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (197, 2353, 20, 3.12, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (198, 2353, 22, 3.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (199, 2353, 18, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (200, 2353, 4, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (201, 2482, 8, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (202, 2482, 15, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (203, 2482, 20, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (204, 2482, 22, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (205, 2482, 19, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (206, 2482, 23, 3.9, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (207, 2482, 6, 3.62, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (208, 2482, 13, 3.4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (209, 2482, 10, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (210, 2482, 4, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (211, 2517, 6, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (212, 2517, 11, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (213, 2517, 16, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (214, 2517, 8, 4.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (215, 2517, 18, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (216, 2517, 13, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (217, 2517, 10, 3.47, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (218, 2517, 15, 3.1, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (219, 2517, 19, 3.07, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (220, 2517, 4, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (221, 2576, 13, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (222, 2576, 10, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (223, 2576, 8, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (224, 2576, 19, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (225, 2576, 20, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (226, 2576, 15, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (227, 2576, 6, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (228, 2576, 2, 3.37, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (229, 2576, 26, 3.34, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (230, 2576, 4, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (231, 2753, 2, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (232, 2753, 6, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (233, 2753, 21, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (234, 2753, 19, 4.23, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (235, 2753, 16, 4.13, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (236, 2753, 13, 4.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (237, 2753, 20, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (238, 2753, 15, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (239, 2753, 8, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (240, 2753, 22, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (241, 2867, 8, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (242, 2867, 18, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (243, 2867, 16, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (244, 2867, 6, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (245, 2867, 11, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (246, 2867, 13, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (247, 2867, 2, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (248, 2867, 19, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (249, 2867, 15, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (250, 2867, 26, 3.72, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (251, 2897, 10, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (252, 2897, 11, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (253, 2897, 6, 4.68, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (254, 2897, 19, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (255, 2897, 2, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (256, 2897, 15, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (257, 2897, 4, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (258, 2897, 8, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (259, 2897, 16, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (260, 2897, 18, 3.82, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (261, 2977, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (262, 2977, 8, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (263, 2977, 19, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (264, 2977, 16, 4.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (265, 2977, 6, 4.67, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (266, 2977, 10, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (267, 2977, 11, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (268, 2977, 23, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (269, 2977, 4, 3.44, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (270, 2977, 13, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (271, 3120, 15, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (272, 3120, 20, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (273, 3120, 10, 4.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (274, 3120, 13, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (275, 3120, 6, 4.24, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (276, 3120, 4, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (277, 3120, 16, 3.7, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (278, 3120, 19, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (279, 3120, 2, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (280, 3120, 8, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (281, 3146, 19, 4.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (282, 3146, 2, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (283, 3146, 15, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (284, 3146, 6, 3.79, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (285, 3146, 18, 3.62, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (286, 3146, 10, 3.42, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (287, 3146, 16, 3.38, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (288, 3146, 8, 3.21, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (289, 3146, 22, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (290, 3146, 13, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (291, 3343, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (292, 3343, 11, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (293, 3343, 2, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (294, 3343, 8, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (295, 3343, 10, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (296, 3343, 22, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (297, 3343, 19, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (298, 3343, 26, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (299, 3343, 6, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (300, 3343, 18, 3.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (301, 3467, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (302, 3467, 2, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (303, 3467, 20, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (304, 3467, 6, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (305, 3467, 8, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (306, 3467, 4, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (307, 3467, 18, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (308, 3467, 21, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (309, 3467, 16, 3.77, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (310, 3467, 26, 3.35, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (311, 3538, 6, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (312, 3538, 16, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (313, 3538, 15, 4.28, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (314, 3538, 20, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (315, 3538, 18, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (316, 3538, 13, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (317, 3538, 2, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (318, 3538, 19, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (319, 3538, 26, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (320, 3538, 4, 3.9, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (321, 3883, 19, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (322, 3883, 13, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (323, 3883, 21, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (324, 3883, 6, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (325, 3883, 8, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (326, 3883, 18, 3.62, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (327, 3883, 2, 3.2, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (328, 3883, 16, 3.11, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (329, 3883, 4, 3.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (330, 3883, 11, 3.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (331, 4610, 5, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (332, 4610, 8, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (333, 4610, 13, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (334, 4610, 6, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (335, 4610, 16, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (336, 4610, 20, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (337, 4610, 2, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (338, 4610, 10, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (339, 4610, 15, 4.25, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (340, 4610, 18, 4.16, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (341, 4771, 26, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (342, 4771, 19, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (343, 4771, 15, 4.51, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (344, 4771, 23, 4.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (345, 4771, 6, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (346, 4771, 4, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (347, 4771, 10, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (348, 4771, 21, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (349, 4771, 18, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (350, 4771, 16, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (351, 4895, 22, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (352, 4895, 15, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (353, 4895, 6, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (354, 4895, 19, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (355, 4895, 8, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (356, 4895, 10, 3.69, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (357, 4895, 13, 3.51, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (358, 4895, 11, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (359, 4895, 26, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (360, 4895, 16, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (361, 4901, 8, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (362, 4901, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (363, 4901, 6, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (364, 4901, 13, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (365, 4901, 16, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (366, 4901, 18, 3.58, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (367, 4901, 2, 3.33, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (368, 4901, 19, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (369, 4901, 4, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (370, 4901, 10, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (371, 5091, 19, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (372, 5091, 8, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (373, 5091, 13, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (374, 5091, 6, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (375, 5091, 16, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (376, 5091, 10, 3.36, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (377, 5091, 7, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (378, 5091, 18, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (379, 5091, 4, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (380, 5091, 26, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (381, 5151, 16, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (382, 5151, 6, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (383, 5151, 10, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (384, 5151, 15, 3.79, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (385, 5151, 8, 3.23, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (386, 5151, 18, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (387, 5151, 7, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (388, 5151, 13, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (389, 5151, 2, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (390, 5151, 19, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (391, 5169, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (392, 5169, 6, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (393, 5169, 18, 4.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (394, 5169, 2, 4.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (395, 5169, 10, 3.76, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (396, 5169, 4, 3.13, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (397, 5169, 19, 3.1, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (398, 5169, 13, 3.1, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (399, 5169, 22, 3.09, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (400, 5169, 20, 3.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (401, 5391, 6, 4.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (402, 5391, 2, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (403, 5391, 15, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (404, 5391, 13, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (405, 5391, 16, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (406, 5391, 10, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (407, 5391, 19, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (408, 5391, 11, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (409, 5391, 22, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (410, 5391, 23, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (411, 5405, 15, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (412, 5405, 2, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (413, 5405, 4, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (414, 5405, 19, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (415, 5405, 6, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (416, 5405, 20, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (417, 5405, 13, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (418, 5405, 16, 3.86, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (419, 5405, 18, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (420, 5405, 10, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (421, 5437, 13, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (422, 5437, 16, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (423, 5437, 22, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (424, 5437, 18, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (425, 5437, 15, 3.23, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (426, 5437, 19, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (427, 5437, 8, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (428, 5437, 26, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (429, 5437, 6, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (430, 5437, 2, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (431, 5528, 22, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (432, 5528, 8, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (433, 5528, 26, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (434, 5528, 6, 4.44, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (435, 5528, 20, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (436, 5528, 19, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (437, 5528, 16, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (438, 5528, 21, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (439, 5528, 11, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (440, 5528, 13, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (441, 5775, 6, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (442, 5775, 13, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (443, 5775, 19, 4.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (444, 5775, 15, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (445, 5775, 22, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (446, 5775, 11, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (447, 5775, 2, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (448, 5775, 18, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (449, 5775, 16, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (450, 5775, 10, 3.8, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (451, 5789, 20, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (452, 5789, 15, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (453, 5789, 13, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (454, 5789, 21, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (455, 5789, 11, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (456, 5789, 6, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (457, 5789, 8, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (458, 5789, 22, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (459, 5789, 26, 3.86, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (460, 5789, 10, 3.32, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (461, 5902, 20, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (462, 5902, 15, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (463, 5902, 10, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (464, 5902, 6, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (465, 5902, 16, 3.11, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (466, 5902, 22, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (467, 5902, 13, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (468, 5902, 11, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (469, 5902, 19, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (470, 5902, 4, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (471, 5976, 20, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (472, 5976, 8, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (473, 5976, 10, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (474, 5976, 13, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (475, 5976, 6, 3.45, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (476, 5976, 16, 3.14, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (477, 5976, 15, 3.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (478, 5976, 19, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (479, 5976, 2, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (480, 5976, 21, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (481, 5977, 10, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (482, 5977, 19, 4.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (483, 5977, 15, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (484, 5977, 6, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (485, 5977, 18, 3.07, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (486, 5977, 16, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (487, 5977, 22, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (488, 5977, 21, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (489, 5977, 2, 2.77, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (490, 5977, 4, 2.76, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (491, 6091, 22, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (492, 6091, 8, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (493, 6091, 15, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (494, 6091, 19, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (495, 6091, 16, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (496, 6091, 6, 3.07, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (497, 6091, 13, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (498, 6091, 11, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (499, 6091, 4, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (500, 6091, 18, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (501, 6106, 15, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (502, 6106, 6, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (503, 6106, 19, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (504, 6106, 20, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (505, 6106, 10, 3.56, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (506, 6106, 8, 3.2, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (507, 6106, 4, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (508, 6106, 22, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (509, 6106, 18, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (510, 6106, 16, 2.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (511, 6132, 20, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (512, 6132, 7, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (513, 6132, 6, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (514, 6132, 19, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (515, 6132, 8, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (516, 6132, 22, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (517, 6132, 13, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (518, 6132, 15, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (519, 6132, 16, 3.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (520, 6132, 4, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (521, 6325, 11, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (522, 6325, 20, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (523, 6325, 8, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (524, 6325, 26, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (525, 6325, 19, 4.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (526, 6325, 18, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (527, 6325, 21, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (528, 6325, 16, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (529, 6325, 15, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (530, 6325, 13, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (531, 6566, 11, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (532, 6566, 19, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (533, 6566, 15, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (534, 6566, 13, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (535, 6566, 16, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (536, 6566, 18, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (537, 6566, 10, 3.34, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (538, 6566, 6, 3.09, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (539, 6566, 8, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (540, 6566, 24, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (541, 6971, 8, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (542, 6971, 10, 4.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (543, 6971, 2, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (544, 6971, 11, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (545, 6971, 20, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (546, 6971, 6, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (547, 6971, 26, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (548, 6971, 16, 3.26, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (549, 6971, 15, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (550, 6971, 18, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (551, 6994, 26, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (552, 6994, 19, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (553, 6994, 10, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (554, 6994, 4, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (555, 6994, 6, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (556, 6994, 20, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (557, 6994, 2, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (558, 6994, 22, 3.52, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (559, 6994, 13, 3.51, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (560, 6994, 15, 3.07, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (561, 7267, 22, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (562, 7267, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (563, 7267, 16, 4.12, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (564, 7267, 13, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (565, 7267, 20, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (566, 7267, 6, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (567, 7267, 8, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (568, 7267, 19, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (569, 7267, 18, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (570, 7267, 26, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (571, 7641, 22, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (572, 7641, 15, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (573, 7641, 2, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (574, 7641, 11, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (575, 7641, 6, 4.11, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (576, 7641, 13, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (577, 7641, 19, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (578, 7641, 8, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (579, 7641, 26, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (580, 7641, 18, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (581, 7821, 19, 4.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (582, 7821, 6, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (583, 7821, 8, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (584, 7821, 20, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (585, 7821, 13, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (586, 7821, 26, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (587, 7821, 16, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (588, 7821, 15, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (589, 7821, 2, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (590, 7821, 18, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (591, 7900, 26, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (592, 7900, 20, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (593, 7900, 6, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (594, 7900, 19, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (595, 7900, 10, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (596, 7900, 16, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (597, 7900, 24, 3.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (598, 7900, 13, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (599, 7900, 8, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (600, 7900, 23, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (601, 8048, 8, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (602, 8048, 20, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (603, 8048, 13, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (604, 8048, 16, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (605, 8048, 10, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (606, 8048, 21, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (607, 8048, 6, 3.42, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (608, 8048, 2, 2.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (609, 8048, 18, 2.75, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (610, 8048, 4, 2.72, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (611, 8148, 22, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (612, 8148, 19, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (613, 8148, 16, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (614, 8148, 13, 3.11, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (615, 8148, 6, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (616, 8148, 15, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (617, 8148, 18, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (618, 8148, 14, 2.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (619, 8148, 10, 2.9, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (620, 8148, 2, 2.81, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (621, 8168, 19, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (622, 8168, 16, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (623, 8168, 10, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (624, 8168, 6, 3.68, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (625, 8168, 15, 3.51, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (626, 8168, 4, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (627, 8168, 13, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (628, 8168, 2, 2.87, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (629, 8168, 22, 2.63, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (630, 8168, 18, 2.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (631, 8235, 8, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (632, 8235, 18, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (633, 8235, 10, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (634, 8235, 13, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (635, 8235, 15, 3.73, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (636, 8235, 6, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (637, 8235, 19, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (638, 8235, 26, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (639, 8235, 20, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (640, 8235, 21, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (641, 8416, 16, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (642, 8416, 14, 4.86, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (643, 8416, 7, 4.11, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (644, 8416, 6, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (645, 8416, 13, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (646, 8416, 26, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (647, 8416, 22, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (648, 8416, 8, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (649, 8416, 19, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (650, 8416, 20, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (651, 8710, 8, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (652, 8710, 18, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (653, 8710, 22, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (654, 8710, 10, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (655, 8710, 6, 3.73, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (656, 8710, 15, 3.24, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (657, 8710, 11, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (658, 8710, 4, 2.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (659, 8710, 16, 2.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (660, 8710, 26, 2.43, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (661, 8823, 6, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (662, 8823, 16, 4.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (663, 8823, 23, 4.86, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (664, 8823, 15, 4.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (665, 8823, 10, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (666, 8823, 19, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (667, 8823, 8, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (668, 8823, 18, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (669, 8823, 4, 2.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (670, 8823, 20, 2.41, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (671, 8875, 10, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (672, 8875, 6, 4.1, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (673, 8875, 24, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (674, 8875, 4, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (675, 8875, 20, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (676, 8875, 19, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (677, 8875, 26, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (678, 8875, 2, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (679, 8875, 13, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (680, 8875, 16, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (681, 8956, 11, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (682, 8956, 20, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (683, 8956, 6, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (684, 8956, 16, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (685, 8956, 15, 3.84, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (686, 8956, 19, 3.62, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (687, 8956, 4, 3.61, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (688, 8956, 8, 3.61, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (689, 8956, 10, 3.28, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (690, 8956, 18, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (691, 9078, 20, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (692, 9078, 18, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (693, 9078, 6, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (694, 9078, 26, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (695, 9078, 10, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (696, 9078, 16, 3.68, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (697, 9078, 4, 3.45, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (698, 9078, 11, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (699, 9078, 15, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (700, 9078, 8, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (701, 9409, 26, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (702, 9409, 23, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (703, 9409, 19, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (704, 9409, 13, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (705, 9409, 15, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (706, 9409, 10, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (707, 9409, 18, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (708, 9409, 6, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (709, 9409, 16, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (710, 9409, 2, 3.67, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (711, 9443, 15, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (712, 9443, 18, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (713, 9443, 6, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (714, 9443, 2, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (715, 9443, 16, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (716, 9443, 19, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (717, 9443, 10, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (718, 9443, 5, 3.87, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (719, 9443, 4, 3.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (720, 9443, 13, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (721, 9768, 13, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (722, 9768, 16, 4.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (723, 9768, 6, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (724, 9768, 8, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (725, 9768, 15, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (726, 9768, 26, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (727, 9768, 10, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (728, 9768, 19, 3.6, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (729, 9768, 2, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (730, 9768, 23, 2.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (731, 10106, 11, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (732, 10106, 6, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (733, 10106, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (734, 10106, 10, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (735, 10106, 19, 4.62, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (736, 10106, 8, 4.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (737, 10106, 4, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (738, 10106, 18, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (739, 10106, 16, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (740, 10106, 26, 3.71, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (741, 10477, 11, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (742, 10477, 13, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (743, 10477, 10, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (744, 10477, 20, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (745, 10477, 15, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (746, 10477, 16, 3.56, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (747, 10477, 18, 3.3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (748, 10477, 19, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (749, 10477, 6, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (750, 10477, 8, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (751, 10662, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (752, 10662, 7, 4.86, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (753, 10662, 6, 4.83, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (754, 10662, 20, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (755, 10662, 22, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (756, 10662, 2, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (757, 10662, 16, 3.35, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (758, 10662, 4, 3.35, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (759, 10662, 19, 3.26, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (760, 10662, 10, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (761, 10893, 8, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (762, 10893, 10, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (763, 10893, 15, 4.09, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (764, 10893, 18, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (765, 10893, 4, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (766, 10893, 16, 3.33, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (767, 10893, 6, 3.13, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (768, 10893, 22, 3.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (769, 10893, 11, 3.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (770, 10893, 19, 3.07, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (771, 11035, 10, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (772, 11035, 6, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (773, 11035, 20, 4.06, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (774, 11035, 15, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (775, 11035, 4, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (776, 11035, 22, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (777, 11035, 11, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (778, 11035, 5, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (779, 11035, 13, 3.53, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (780, 11035, 26, 3.22, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (781, 11044, 26, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (782, 11044, 6, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (783, 11044, 15, 4.47, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (784, 11044, 13, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (785, 11044, 19, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (786, 11044, 10, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (787, 11044, 23, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (788, 11044, 8, 3.68, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (789, 11044, 18, 3.56, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (790, 11044, 4, 3.5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (791, 11072, 8, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (792, 11072, 19, 4.8, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (793, 11072, 23, 3.8, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (794, 11072, 13, 3.08, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (795, 11072, 5, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (796, 11072, 22, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (797, 11072, 26, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (798, 11072, 7, 2.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (799, 11072, 11, 2.9, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (800, 11072, 18, 2.52, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (801, 11310, 13, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (802, 11310, 16, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (803, 11310, 18, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (804, 11310, 15, 3.22, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (805, 11310, 8, 3.2, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (806, 11310, 6, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (807, 11310, 19, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (808, 11310, 10, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (809, 11310, 4, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (810, 11310, 26, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (811, 12812, 20, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (812, 12812, 11, 4.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (813, 12812, 13, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (814, 12812, 10, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (815, 12812, 6, 3.36, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (816, 12812, 22, 3.32, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (817, 12812, 26, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (818, 12812, 18, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (819, 12812, 16, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (820, 12812, 23, 2.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (821, 12941, 20, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (822, 12941, 13, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (823, 12941, 6, 4.9, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (824, 12941, 15, 4.13, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (825, 12941, 22, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (826, 12941, 8, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (827, 12941, 16, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (828, 12941, 2, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (829, 12941, 21, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (830, 12941, 26, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (831, 13065, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (832, 13065, 8, 4.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (833, 13065, 13, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (834, 13065, 16, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (835, 13065, 6, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (836, 13065, 10, 3.43, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (837, 13065, 19, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (838, 13065, 11, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (839, 13065, 2, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (840, 13065, 4, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (841, 13111, 11, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (842, 13111, 7, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (843, 13111, 15, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (844, 13111, 18, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (845, 13111, 6, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (846, 13111, 19, 3.67, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (847, 13111, 26, 3.2, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (848, 13111, 13, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (849, 13111, 8, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (850, 13111, 16, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (851, 13159, 20, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (852, 13159, 19, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (853, 13159, 6, 4.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (854, 13159, 15, 4.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (855, 13159, 18, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (856, 13159, 16, 3.6, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (857, 13159, 8, 3.52, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (858, 13159, 2, 3.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (859, 13159, 4, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (860, 13159, 26, 3.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (861, 13187, 20, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (862, 13187, 22, 4.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (863, 13187, 16, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (864, 13187, 15, 4.56, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (865, 13187, 19, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (866, 13187, 23, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (867, 13187, 2, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (868, 13187, 6, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (869, 13187, 21, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (870, 13187, 13, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (871, 15185, 10, 4.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (872, 15185, 22, 4.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (873, 15185, 19, 4.88, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (874, 15185, 6, 4.87, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (875, 15185, 2, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (876, 15185, 18, 3.54, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (877, 15185, 16, 3.53, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (878, 15185, 8, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (879, 15185, 15, 2.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (880, 15185, 21, 2.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (881, 15258, 10, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (882, 15258, 11, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (883, 15258, 6, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (884, 15258, 20, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (885, 15258, 15, 3.38, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (886, 15258, 8, 3.28, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (887, 15258, 26, 3.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (888, 15258, 4, 3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (889, 15258, 16, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (890, 15258, 21, 2.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (891, 15396, 20, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (892, 15396, 7, 4.86, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (893, 15396, 5, 4.86, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (894, 15396, 18, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (895, 15396, 15, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (896, 15396, 23, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (897, 15396, 19, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (898, 15396, 6, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (899, 15396, 16, 3.79, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (900, 15396, 4, 3.46, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (901, 15469, 10, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (902, 15469, 11, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (903, 15469, 20, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (904, 15469, 16, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (905, 15469, 6, 4.52, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (906, 15469, 15, 4.34, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (907, 15469, 18, 4.29, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (908, 15469, 13, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (909, 15469, 8, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (910, 15469, 26, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (911, 15871, 20, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (912, 15871, 6, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (913, 15871, 4, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (914, 15871, 11, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (915, 15871, 8, 4.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (916, 15871, 26, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (917, 15871, 10, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (918, 15871, 16, 3.92, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (919, 15871, 22, 3.53, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (920, 15871, 18, 3.43, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (921, 16305, 26, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (922, 16305, 21, 4.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (923, 16305, 20, 4.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (924, 16305, 15, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (925, 16305, 16, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (926, 16305, 6, 3.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (927, 16305, 4, 3.72, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (928, 16305, 19, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (929, 16305, 13, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (930, 16305, 18, 2.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (931, 16364, 20, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (932, 16364, 16, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (933, 16364, 19, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (934, 16364, 8, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (935, 16364, 18, 4.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (936, 16364, 13, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (937, 16364, 21, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (938, 16364, 22, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (939, 16364, 2, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (940, 16364, 6, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (941, 16862, 18, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (942, 16862, 6, 4.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (943, 16862, 13, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (944, 16862, 16, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (945, 16862, 10, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (946, 16862, 21, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (947, 16862, 19, 3.8, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (948, 16862, 8, 3.78, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (949, 16862, 2, 3.26, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (950, 16862, 4, 3.12, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (951, 17401, 20, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (952, 17401, 13, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (953, 17401, 6, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (954, 17401, 10, 4.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (955, 17401, 15, 4.04, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (956, 17401, 19, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (957, 17401, 8, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (958, 17401, 2, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (959, 17401, 18, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (960, 17401, 16, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (961, 17655, 6, 4.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (962, 17655, 19, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (963, 17655, 15, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (964, 17655, 13, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (965, 17655, 2, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (966, 17655, 18, 3.52, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (967, 17655, 10, 3.52, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (968, 17655, 16, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (969, 17655, 8, 3.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (970, 17655, 26, 2.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (971, 18507, 20, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (972, 18507, 13, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (973, 18507, 16, 4.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (974, 18507, 8, 4.05, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (975, 18507, 15, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (976, 18507, 14, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (977, 18507, 21, 3.97, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (978, 18507, 6, 3.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (979, 18507, 22, 3.72, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (980, 18507, 26, 3.3, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (981, 30514, 8, 4.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (982, 30514, 13, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (983, 30514, 18, 3.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (984, 30514, 10, 3.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (985, 30514, 16, 3.89, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (986, 30514, 22, 3.88, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (987, 30514, 6, 3.63, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (988, 30514, 2, 2.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (989, 30514, 19, 2.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (990, 30514, 11, 2.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (991, 32022, 15, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (992, 32022, 6, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (993, 32022, 22, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (994, 32022, 19, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (995, 32022, 13, 5, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (996, 32022, 16, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (997, 32022, 10, 4.01, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (998, 32022, 23, 4, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (999, 32022, 8, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1000, 32022, 24, 3.95, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1001, 44780, 10, 4.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1002, 44780, 20, 4.88, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1003, 44780, 19, 4.83, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1004, 44780, 6, 4.81, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1005, 44780, 15, 4.13, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1006, 44780, 26, 3.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1007, 44780, 8, 3.94, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1008, 44780, 22, 2.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1009, 44780, 16, 2.93, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1010, 44780, 7, 2.91, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1011, 56901, 19, 4.96, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1012, 56901, 8, 4.02, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1013, 56901, 6, 3.99, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1014, 56901, 15, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1015, 56901, 22, 3.98, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1016, 56901, 13, 3.55, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1017, 56901, 10, 3.27, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1018, 56901, 4, 3.24, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1019, 56901, 21, 3.03, '每日推荐', '2026-02-20 17:18:10');
INSERT INTO `recommendations` VALUES (1020, 56901, 16, 3.01, '每日推荐', '2026-02-20 17:18:10');

-- ----------------------------
-- Table structure for user_histories
-- ----------------------------
DROP TABLE IF EXISTS `user_histories`;
CREATE TABLE `user_histories`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户id',
  `movie_id` int NOT NULL COMMENT '电影id',
  `behavior_type` enum('browse','watch','collect','favorite') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '行为类别',
  `create_time` datetime NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `movie_id`(`movie_id` ASC) USING BTREE,
  INDEX `ix_user_histories_user_id`(`user_id` ASC) USING BTREE,
  INDEX `ix_user_histories_behavior_type`(`behavior_type` ASC) USING BTREE,
  CONSTRAINT `user_histories_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `user_histories_ibfk_2` FOREIGN KEY (`movie_id`) REFERENCES `movies` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 141 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of user_histories
-- ----------------------------
INSERT INTO `user_histories` VALUES (108, 27, 2, 'browse', '2026-02-20 12:47:50');
INSERT INTO `user_histories` VALUES (109, 27, 2, 'collect', '2026-02-20 12:47:51');
INSERT INTO `user_histories` VALUES (110, 27, 2, 'watch', '2026-02-20 12:47:51');
INSERT INTO `user_histories` VALUES (111, 27, 2, 'browse', '2026-02-20 12:53:26');
INSERT INTO `user_histories` VALUES (112, 27, 2, 'browse', '2026-02-20 13:42:48');
INSERT INTO `user_histories` VALUES (113, 27, 2, 'favorite', '2026-02-20 13:42:57');
INSERT INTO `user_histories` VALUES (114, 27, 4, 'browse', '2026-02-20 13:52:21');
INSERT INTO `user_histories` VALUES (115, 27, 4, 'collect', '2026-02-20 13:52:22');
INSERT INTO `user_histories` VALUES (116, 27, 5, 'browse', '2026-02-20 13:52:25');
INSERT INTO `user_histories` VALUES (117, 27, 5, 'watch', '2026-02-20 13:52:26');
INSERT INTO `user_histories` VALUES (118, 27, 7, 'browse', '2026-02-20 13:52:28');
INSERT INTO `user_histories` VALUES (119, 27, 7, 'favorite', '2026-02-20 13:52:28');
INSERT INTO `user_histories` VALUES (120, 27, 8, 'browse', '2026-02-20 13:52:31');
INSERT INTO `user_histories` VALUES (121, 27, 6, 'browse', '2026-02-20 15:04:47');
INSERT INTO `user_histories` VALUES (122, 27, 6, 'browse', '2026-02-20 15:08:12');
INSERT INTO `user_histories` VALUES (124, 27, 6, 'watch', '2026-02-20 15:08:17');
INSERT INTO `user_histories` VALUES (128, 27, 6, 'favorite', '2026-02-20 15:08:36');
INSERT INTO `user_histories` VALUES (129, 27, 4, 'browse', '2026-02-20 15:15:48');
INSERT INTO `user_histories` VALUES (131, 27, 4, 'favorite', '2026-02-20 15:15:51');
INSERT INTO `user_histories` VALUES (132, 27, 4, 'watch', '2026-02-20 15:15:51');
INSERT INTO `user_histories` VALUES (133, 27, 4, 'browse', '2026-02-20 15:37:22');
INSERT INTO `user_histories` VALUES (134, 27, 4, 'browse', '2026-02-20 15:42:25');
INSERT INTO `user_histories` VALUES (135, 27, 4, 'browse', '2026-02-20 15:56:02');
INSERT INTO `user_histories` VALUES (136, 27, 4, 'browse', '2026-02-20 15:57:07');
INSERT INTO `user_histories` VALUES (137, 27, 4, 'browse', '2026-02-20 15:58:44');
INSERT INTO `user_histories` VALUES (138, 27, 4, 'browse', '2026-02-20 16:01:50');
INSERT INTO `user_histories` VALUES (139, 27, 4, 'browse', '2026-02-20 16:13:47');
INSERT INTO `user_histories` VALUES (140, 27, 4, 'browse', '2026-02-20 16:17:45');

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户名',
  `password` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '密码',
  `avatar` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '头像url',
  `is_admin` tinyint(1) NOT NULL COMMENT '是否为管理员',
  `is_active` tinyint(1) NOT NULL COMMENT '账号是否激活',
  `interests` json NULL COMMENT '兴趣tag',
  `create_time` datetime NULL DEFAULT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `ix_users_username`(`username` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 56902 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of users
-- ----------------------------
INSERT INTO `users` VALUES (1, 'admin1', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 1, 1, NULL, '2026-02-16 05:43:02');
INSERT INTO `users` VALUES (27, 'admin', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 1, 1, NULL, '2026-02-16 00:51:54');
INSERT INTO `users` VALUES (239, 'user239', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:40');
INSERT INTO `users` VALUES (623, 'user623', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:05');
INSERT INTO `users` VALUES (817, 'user817', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:05');
INSERT INTO `users` VALUES (899, 'user899', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:43');
INSERT INTO `users` VALUES (916, 'user916', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:01');
INSERT INTO `users` VALUES (922, 'user922', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:48');
INSERT INTO `users` VALUES (964, 'user964', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:48');
INSERT INTO `users` VALUES (1303, 'user1303', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:59');
INSERT INTO `users` VALUES (1445, 'user1445', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:47');
INSERT INTO `users` VALUES (1557, 'user1557', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:01');
INSERT INTO `users` VALUES (1708, 'user1708', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:06');
INSERT INTO `users` VALUES (1947, 'user1947', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:54');
INSERT INTO `users` VALUES (1979, 'user1979', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:42');
INSERT INTO `users` VALUES (1990, 'user1990', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:41');
INSERT INTO `users` VALUES (2091, 'user2091', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:50');
INSERT INTO `users` VALUES (2122, 'user2122', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:50');
INSERT INTO `users` VALUES (2324, 'user2324', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:55');
INSERT INTO `users` VALUES (2353, 'user2353', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:43');
INSERT INTO `users` VALUES (2482, 'user2482', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:07');
INSERT INTO `users` VALUES (2517, 'user2517', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:53');
INSERT INTO `users` VALUES (2576, 'user2576', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:44');
INSERT INTO `users` VALUES (2753, 'user2753', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:46');
INSERT INTO `users` VALUES (2867, 'user2867', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:45');
INSERT INTO `users` VALUES (2897, 'user2897', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:03');
INSERT INTO `users` VALUES (2977, 'user2977', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:45');
INSERT INTO `users` VALUES (3120, 'user3120', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:05');
INSERT INTO `users` VALUES (3146, 'user3146', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:49');
INSERT INTO `users` VALUES (3343, 'user3343', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:42');
INSERT INTO `users` VALUES (3467, 'user3467', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:49');
INSERT INTO `users` VALUES (3538, 'user3538', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:45');
INSERT INTO `users` VALUES (3883, 'user3883', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:04');
INSERT INTO `users` VALUES (4610, 'user4610', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:43');
INSERT INTO `users` VALUES (4771, 'user4771', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:56');
INSERT INTO `users` VALUES (4895, 'user4895', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:57');
INSERT INTO `users` VALUES (4901, 'user4901', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:02');
INSERT INTO `users` VALUES (5091, 'user5091', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:00');
INSERT INTO `users` VALUES (5151, 'user5151', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:47');
INSERT INTO `users` VALUES (5169, 'user5169', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:04');
INSERT INTO `users` VALUES (5391, 'user5391', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:56');
INSERT INTO `users` VALUES (5405, 'user5405', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:03');
INSERT INTO `users` VALUES (5437, 'user5437', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:58');
INSERT INTO `users` VALUES (5528, 'user5528', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:03');
INSERT INTO `users` VALUES (5775, 'user5775', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:53');
INSERT INTO `users` VALUES (5789, 'user5789', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:56');
INSERT INTO `users` VALUES (5902, 'user5902', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:09');
INSERT INTO `users` VALUES (5976, 'user5976', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:04');
INSERT INTO `users` VALUES (5977, 'user5977', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:41');
INSERT INTO `users` VALUES (6091, 'user6091', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:42');
INSERT INTO `users` VALUES (6106, 'user6106', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:02');
INSERT INTO `users` VALUES (6132, 'user6132', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:43');
INSERT INTO `users` VALUES (6325, 'user6325', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:58');
INSERT INTO `users` VALUES (6566, 'user6566', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:47');
INSERT INTO `users` VALUES (6971, 'user6971', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:53');
INSERT INTO `users` VALUES (6994, 'user6994', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:00');
INSERT INTO `users` VALUES (7267, 'user7267', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:50');
INSERT INTO `users` VALUES (7641, 'user7641', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:55');
INSERT INTO `users` VALUES (7821, 'user7821', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:06');
INSERT INTO `users` VALUES (7900, 'user7900', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:44');
INSERT INTO `users` VALUES (8048, 'user8048', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:45');
INSERT INTO `users` VALUES (8148, 'user8148', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:09');
INSERT INTO `users` VALUES (8168, 'user8168', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:53');
INSERT INTO `users` VALUES (8235, 'user8235', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:46');
INSERT INTO `users` VALUES (8416, 'user8416', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:04');
INSERT INTO `users` VALUES (8710, 'user8710', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:54');
INSERT INTO `users` VALUES (8823, 'user8823', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:41');
INSERT INTO `users` VALUES (8875, 'user8875', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:02');
INSERT INTO `users` VALUES (8956, 'user8956', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:02');
INSERT INTO `users` VALUES (9078, 'user9078', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:59');
INSERT INTO `users` VALUES (9409, 'user9409', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:46');
INSERT INTO `users` VALUES (9443, 'user9443', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:01');
INSERT INTO `users` VALUES (9768, 'user9768', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:50');
INSERT INTO `users` VALUES (10106, 'user10106', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:59');
INSERT INTO `users` VALUES (10477, 'user10477', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:54');
INSERT INTO `users` VALUES (10662, 'user10662', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:00');
INSERT INTO `users` VALUES (10893, 'user10893', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:47');
INSERT INTO `users` VALUES (11035, 'user11035', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:08');
INSERT INTO `users` VALUES (11044, 'user11044', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:41');
INSERT INTO `users` VALUES (11072, 'user11072', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:52');
INSERT INTO `users` VALUES (11310, 'user11310', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:49');
INSERT INTO `users` VALUES (12812, 'user12812', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:07');
INSERT INTO `users` VALUES (12941, 'user12941', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:09');
INSERT INTO `users` VALUES (13065, 'user13065', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:52');
INSERT INTO `users` VALUES (13111, 'user13111', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:08');
INSERT INTO `users` VALUES (13159, 'user13159', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:52');
INSERT INTO `users` VALUES (13187, 'user13187', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:06');
INSERT INTO `users` VALUES (15185, 'user15185', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:56');
INSERT INTO `users` VALUES (15258, 'user15258', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:58');
INSERT INTO `users` VALUES (15396, 'user15396', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:51');
INSERT INTO `users` VALUES (15469, 'user15469', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:10');
INSERT INTO `users` VALUES (15871, 'user15871', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:48');
INSERT INTO `users` VALUES (16305, 'user16305', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:08');
INSERT INTO `users` VALUES (16364, 'user16364', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:57');
INSERT INTO `users` VALUES (16862, 'user16862', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:07');
INSERT INTO `users` VALUES (17401, 'user17401', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:51');
INSERT INTO `users` VALUES (17655, 'user17655', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:57');
INSERT INTO `users` VALUES (18507, 'user18507', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:58');
INSERT INTO `users` VALUES (30514, 'user30514', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:55');
INSERT INTO `users` VALUES (32022, 'user32022', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:51:51');
INSERT INTO `users` VALUES (44780, 'user44780', '$2b$12$V/Jz8XkcwvZvIT45O3qQ4OY4Hf8RoYtxek3POiPzx19lA8o5WXo06', NULL, 0, 1, NULL, '2026-02-16 00:52:00');
INSERT INTO `users` VALUES (56901, 'testuser', '$2b$12$ZZxGRsQQ6.qM90LL8mpePOkahC2J7MSl58xRmXpG22kn5dJZaOrGi', NULL, 0, 1, NULL, '2026-02-19 14:32:14');

SET FOREIGN_KEY_CHECKS = 1;
