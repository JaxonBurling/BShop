-- ============================================================
-- 晴川优品电商系统 - 数据库初始化脚本（适用于 MySQL 8.x）
-- 使用方式：
--   mysql -u root -p --default-character-set=utf8mb4 < init.sql
-- 或在 Navicat / MySQL Workbench 中直接运行本文件。
--
-- 注意：脚本会删除并重建 qingchuan_mall 库中的业务表，
--      已有数据会被清空，请勿直接对生产库执行。
-- ============================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

CREATE DATABASE IF NOT EXISTS `qingchuan_mall`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE `qingchuan_mall`;

DROP TABLE IF EXISTS `order_items`;
DROP TABLE IF EXISTS `orders`;
DROP TABLE IF EXISTS `cart_items`;
DROP TABLE IF EXISTS `products`;
DROP TABLE IF EXISTS `categories`;
DROP TABLE IF EXISTS `users`;
DROP TABLE IF EXISTS `admins`;

-- ------------------------------------------------------------
-- 管理员表
-- ------------------------------------------------------------
CREATE TABLE `admins` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `username` VARCHAR(32) NOT NULL,
  `password_hash` VARCHAR(255) NOT NULL,
  `avatar` VARCHAR(255) NOT NULL DEFAULT '',
  `last_login_at` DATETIME NULL DEFAULT NULL,
  `last_login_ip` VARCHAR(64) NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_admins_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 会员表
-- ------------------------------------------------------------
CREATE TABLE `users` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `username` VARCHAR(32) NOT NULL,
  `password_hash` VARCHAR(255) NOT NULL,
  `nickname` VARCHAR(32) NOT NULL DEFAULT '',
  `phone` VARCHAR(20) NOT NULL DEFAULT '',
  `avatar` VARCHAR(255) NOT NULL DEFAULT '',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '1 正常，0 禁用',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_users_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 商品分类表（pid = 0 为一级分类，一级分类下挂二级分类）
-- ------------------------------------------------------------
CREATE TABLE `categories` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(40) NOT NULL,
  `pid` INT NOT NULL DEFAULT 0,
  `picture` VARCHAR(255) NOT NULL DEFAULT '',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_categories_pid` (`pid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 商品表
-- ------------------------------------------------------------
CREATE TABLE `products` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `subtitle` VARCHAR(160) NOT NULL DEFAULT '',
  `category_id` INT NOT NULL,
  `price` DECIMAL(10,2) NOT NULL,
  `original_price` DECIMAL(10,2) NULL DEFAULT NULL,
  `stock` INT NOT NULL DEFAULT 0,
  `sales` INT NOT NULL DEFAULT 0,
  `picture` VARCHAR(255) NOT NULL DEFAULT '',
  `album` JSON NOT NULL,
  `spec` VARCHAR(120) NOT NULL DEFAULT '',
  `description` TEXT NOT NULL,
  `on_sale` TINYINT(1) NOT NULL DEFAULT 1,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_products_category_id` (`category_id`),
  KEY `idx_products_on_sale` (`on_sale`),
  CONSTRAINT `fk_products_category`
    FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 购物车表
-- ------------------------------------------------------------
CREATE TABLE `cart_items` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `user_id` INT NOT NULL,
  `product_id` INT NOT NULL,
  `quantity` INT NOT NULL DEFAULT 1,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_cart_user_product` (`user_id`, `product_id`),
  KEY `idx_cart_product_id` (`product_id`),
  CONSTRAINT `fk_cart_user`
    FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_cart_product`
    FOREIGN KEY (`product_id`) REFERENCES `products` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 订单表
-- 状态：pending_payment 待支付、pending_shipping 待发货、
--       pending_receipt 待收货、completed 已完成、cancelled 已取消
-- ------------------------------------------------------------
CREATE TABLE `orders` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `order_no` VARCHAR(32) NOT NULL,
  `user_id` INT NOT NULL,
  `total_amount` DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  `status` VARCHAR(24) NOT NULL DEFAULT 'pending_payment',
  `receiver_name` VARCHAR(30) NOT NULL,
  `receiver_phone` VARCHAR(20) NOT NULL,
  `receiver_address` VARCHAR(255) NOT NULL,
  `remark` VARCHAR(255) NOT NULL DEFAULT '',
  `payment_time` DATETIME NULL DEFAULT NULL,
  `shipping_time` DATETIME NULL DEFAULT NULL,
  `complete_time` DATETIME NULL DEFAULT NULL,
  `cancel_time` DATETIME NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_orders_order_no` (`order_no`),
  KEY `idx_orders_user_id` (`user_id`),
  KEY `idx_orders_status` (`status`),
  KEY `idx_orders_created_at` (`created_at`),
  CONSTRAINT `fk_orders_user`
    FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 订单明细表（保存下单时的商品快照，商品删除后订单仍可查询）
-- ------------------------------------------------------------
CREATE TABLE `order_items` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `order_id` INT NOT NULL,
  `product_id` INT NULL DEFAULT NULL,
  `product_name` VARCHAR(100) NOT NULL,
  `product_picture` VARCHAR(255) NOT NULL DEFAULT '',
  `spec` VARCHAR(120) NOT NULL DEFAULT '',
  `price` DECIMAL(10,2) NOT NULL,
  `quantity` INT NOT NULL,
  `subtotal` DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_order_items_order_id` (`order_id`),
  KEY `idx_order_items_product_id` (`product_id`),
  CONSTRAINT `fk_order_items_order`
    FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_order_items_product`
    FOREIGN KEY (`product_id`) REFERENCES `products` (`id`)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 演示数据
-- ============================================================

-- 管理员账号（密码以哈希形式保存）
INSERT INTO `admins` (`id`, `username`, `password_hash`, `avatar`) VALUES
(1, 'admin', 'scrypt:32768:8:1$xedW22JEj36G7wUM$3841fe79ac3163030081e9d0cf9f735cd3b21d0f1184c53c91ed81b9babd5bc64f2f38c76261674fdb04a511074f107596ebf5e2e22ef1f6756e608a80507ea8', '');

-- 会员账号（密码以哈希形式保存）
INSERT INTO `users` (`id`, `username`, `password_hash`, `nickname`, `phone`, `avatar`, `status`, `created_at`, `updated_at`) VALUES
(1, 'demo', 'scrypt:32768:8:1$kwV0bcowzaLMpgTF$9c920bc6d440cea69f440fbdc628be4cc00b447b4e98ac3244d22655207e35fe5f6940d6ccc921b15b329faab9608afbbbce2a5fe20767e3b7b0ecd3a611cd6c', '小晴', '13800001234', '', 1, DATE_SUB(NOW(), INTERVAL 8 MONTH), DATE_SUB(NOW(), INTERVAL 8 MONTH)),
(2, 'test', 'scrypt:32768:8:1$OLtTX246X5THqZY2$373f0790152ca5b0466078d716bb97bc65bed60a0b350bbc0b81021ca1d867caa54ad7eeb05481b9ddc16bbaec0808cd30f0ab3df07df96d9e1eae6225e7136d', '阿川', '13900005678', '', 1, DATE_SUB(NOW(), INTERVAL 7 MONTH), DATE_SUB(NOW(), INTERVAL 7 MONTH));

-- 一级分类
INSERT INTO `categories` (`id`, `name`, `pid`, `picture`) VALUES
(1, '数码影音', 0, '/uploads/categories/digital.jpg'),
(2, '家居生活', 0, '/uploads/categories/home.jpg'),
(3, '服饰鞋包', 0, '/uploads/categories/fashion.jpg'),
(4, '美妆个护', 0, '/uploads/categories/beauty.jpg'),
(5, '食品饮品', 0, '/uploads/categories/food.jpg');

-- 二级分类
INSERT INTO `categories` (`id`, `name`, `pid`, `picture`) VALUES
(11, '耳机音响', 1, ''),
(12, '智能穿戴', 1, ''),
(13, '数码配件', 1, ''),
(14, '灯具照明', 2, ''),
(15, '餐厨水具', 2, ''),
(16, '香薰家纺', 2, ''),
(17, '潮流鞋服', 3, ''),
(18, '箱包配饰', 3, ''),
(19, '香氛护肤', 4, ''),
(20, '美妆彩妆', 4, ''),
(21, '咖啡冲饮', 5, ''),
(22, '休闲零食', 5, '');

-- 18 件商品
INSERT INTO `products`
(`id`, `name`, `subtitle`, `category_id`, `price`, `original_price`, `stock`, `sales`, `picture`, `album`, `spec`, `description`, `on_sale`) VALUES
(1, '云感主动降噪耳机', '40小时续航，沉浸式主动降噪', 11, 399.00, 499.00, 120, 268, '/uploads/products/headphones.jpg', JSON_ARRAY(), '曜石黑 / 头戴式 / 蓝牙5.3',
 '采用40mm动圈单元与混合主动降噪方案，最高可降低约35dB环境噪声。\n\n单次充电续航约40小时，支持快充10分钟聆听3小时；蛋白皮耳罩柔软透气，长时间佩戴依然舒适。\n\n包装清单：耳机 ×1、USB-C 充电线 ×1、3.5mm 音频线 ×1、收纳袋 ×1。', 1),
(2, '轻悦真无线耳机', '轻至4.2g，通勤路上的好声音', 11, 199.00, 249.00, 200, 186, '/uploads/products/earbuds.jpg', JSON_ARRAY(), '云雾白 / 入耳式 / 充电仓',
 '单只耳机仅重4.2g，入耳曲线经过多次调校，久戴不胀耳。\n\n蓝牙5.3连接稳定，开盖即连；配合充电仓可实现约24小时综合续航，满足通勤与运动需求。\n\n支持触控操作与通话降噪，日常使用更省心。', 1),
(3, '律动桌面蓝牙音箱', '小体积也有澎湃低音', 11, 329.00, 399.00, 80, 74, '/uploads/products/speaker.jpg', JSON_ARRAY(), '松石绿 / 2.0声道 / 蓝牙5.0',
 '双单元声学结构搭配低音反射设计，在小体积下带来饱满有力的低频表现。\n\n支持蓝牙5.0与3.5mm有线输入，桌面、书架、床头都能轻松摆放。\n\n复古松石绿配色，为空间增添一抹克制的亮色。', 1),
(4, '极简方糖智能手表', '全天候健康监测，抬腕即见', 12, 599.00, 699.00, 60, 92, '/uploads/products/smartwatch.jpg', JSON_ARRAY(), '星光银 / 42mm / 硅胶表带',
 '方形极简表盘搭配星光银中框，通勤和运动场景都自然适配。\n\n支持心率、血氧、睡眠与日常运动记录，重要消息抬腕即可查看。\n\n轻量化机身与亲肤硅胶表带，带来近乎无感的佩戴体验。', 1),
(5, '静音无线键盘', '安静敲击，桌面更清爽', 13, 159.00, 199.00, 150, 131, '/uploads/products/keyboard.jpg', JSON_ARRAY(), '纯白 / 87键 / 2.4G+蓝牙',
 '紧凑87键布局保留常用功能键，为桌面留出更多空间。\n\n剪刀脚静音结构，敲击轻盈安静，适合办公室与宿舍使用。\n\n支持2.4G接收器与蓝牙双模连接，可在多设备间切换。', 1),
(6, '暖光阅读台灯', '把夜晚读成一束温柔的光', 14, 129.00, 169.00, 100, 205, '/uploads/products/lamp.jpg', JSON_ARRAY(), '雾灰 / 三档调光 / 护眼暖光',
 '雾灰金属灯罩搭配可调节灯臂，利落线条让它成为桌面上的安静装饰。\n\n三档暖光可调，阅读、书写、夜灯场景一键切换；光线柔和均匀，减少眩光干扰。\n\n适合床头、书桌与工作台。', 1),
(7, '手作陶瓷马克杯', '一只杯子，盛下清晨的仪式感', 15, 49.00, 59.00, 300, 412, '/uploads/products/mug.jpg', JSON_ARRAY(), '奶白 / 350ml / 高温釉下彩',
 '圆润杯身与细腻釉面，握在手里是恰到好处的温润。\n\n350ml容量，咖啡、牛奶、花果茶都合适；高温釉下彩工艺，日常清洗更安心。\n\n简约奶白色，放在任何桌面都不突兀。', 1),
(8, '雪松香氛蜡烛', '木质调香气，让房间慢下来', 16, 89.00, 109.00, 90, 157, '/uploads/products/candle.jpg', JSON_ARRAY(), '雪松苔藓 / 180g / 约燃烧35小时',
 '前调是清冷雪松，中后调逐渐浮现苔藓与琥珀的温暖气息。\n\n天然大豆蜡与棉质烛芯，燃烧稳定，香气扩散柔和。\n\n适合睡前、阅读或独处时点燃，为房间留一段慢下来的时间。', 1),
(9, '云朵针织抱枕', '软糯亲肤，靠在沙发上就不想起来', 16, 69.00, 89.00, 160, 143, '/uploads/products/cushion.jpg', JSON_ARRAY(), '奶油黄 / 45×45cm / 仿羊绒',
 '仿羊绒针织面料，触感软糯，四季使用都舒适。\n\n45×45cm尺寸，适合沙发、飘窗与床头；奶油黄配色让空间更显明亮温暖。\n\n隐藏式拉链设计，枕套可拆洗。', 1),
(10, '雾灰重磅连帽卫衣', '简洁廓形，一件穿三季', 17, 229.00, 289.00, 110, 118, '/uploads/products/hoodie.jpg', JSON_ARRAY(), '雾灰 / 360g重磅 / M-L-XL',
 '360g重磅棉质面料，挺括有型，不易变形。\n\n简洁连帽设计搭配宽松廓形，春秋单穿、冬季内搭都合适。\n\n肩线自然落肩，日常通勤和周末出行都能轻松驾驭。', 1),
(11, '城市通勤双肩包', '轻装出行，装下工作与日常', 18, 269.00, 329.00, 75, 96, '/uploads/products/backpack.jpg', JSON_ARRAY(), '藏青 / 18L / 15.6英寸电脑仓',
 '18L容量满足日常通勤，独立电脑仓可放入15.6英寸笔记本。\n\n藏青色耐磨面料，低调耐看；背部透气减压设计，长时间背负更轻松。\n\n前侧隐藏拉链袋与两侧水杯袋，让随身小物各归其位。', 1),
(12, '轻量偏光太阳镜', '复古圆框，给夏天加一层滤镜', 18, 149.00, 189.00, 130, 88, '/uploads/products/sunglasses.jpg', JSON_ARRAY(), '茶绿 / 偏光镜片 / UV400',
 '复古圆框造型配合茶绿色偏光镜片，修饰脸型的同时柔化强光。\n\nUV400防护，适合通勤、自驾与旅行；轻量金属镜架减轻鼻梁负担。\n\n随镜附赠收纳镜盒与擦镜布。', 1),
(13, '琥珀木质调香水', '温暖木质尾调，留香一整日', 19, 359.00, 429.00, 55, 67, '/uploads/products/perfume.jpg', JSON_ARRAY(), '琥珀木质 / 50ml / EDP',
 '以清透柑橘作为开场，随后转入雪松与琥珀的温暖木质尾调。\n\nEDP浓度留香持久，气息干净而有存在感，适合秋冬与夜晚。\n\n50ml玻璃瓶身，自用或作为礼物都很合适。', 1),
(14, '山茶花修护精华油', '以油养肤，修护干燥与紧绷', 19, 189.00, 229.00, 85, 102, '/uploads/products/serum.jpg', JSON_ARRAY(), '山茶花籽油 / 30ml / 滴管瓶',
 '以山茶花籽油为核心成分，质地轻盈易吸收，帮助缓解干燥与紧绷感。\n\n可单独作为精华使用，也可混入面霜或粉底液，提升滋润度。\n\n滴管设计方便控制用量，建议夜间使用。', 1),
(15, '柔雾丝绒口红', '一抹显气色，轻薄不拔干', 20, 169.00, 199.00, 95, 154, '/uploads/products/lipstick.jpg', JSON_ARRAY(), '玫瑰豆沙 / 3.5g / 哑光丝绒',
 '柔雾丝绒质地，上唇轻薄不厚重，玫瑰豆沙色调温和显气色。\n\n添加保湿成分，减少拔干感，日常通勤或约会都自然。\n\n外壳简约利落，放在随身包里方便补妆。', 1),
(16, '精品烘焙咖啡豆', '新鲜烘焙，一杯唤醒早晨', 21, 79.00, 99.00, 200, 231, '/uploads/products/coffee.jpg', JSON_ARRAY(), '中深烘焙 / 227g / 坚果可可调',
 '精选阿拉比卡咖啡豆，中深烘焙，入口带有坚果与可可的醇厚风味。\n\n小批量新鲜烘焙，适合意式浓缩、美式与拿铁；建议开封后一个月内饮用完毕。\n\n227g密封包装，并配有单向排气阀。', 1),
(17, '高山云雾绿茶', '高山云雾间，一口清冽回甘', 21, 99.00, 129.00, 140, 173, '/uploads/products/tea.jpg', JSON_ARRAY(), '明前嫩芽 / 100g / 清香型',
 '产自高山云雾茶园，采摘明前嫩芽，汤色清亮，入口清冽回甘。\n\n清香型绿茶适合用80~85℃水温冲泡，避免沸水久泡带来的苦涩。\n\n100g独立密封包装，锁住春日鲜香。', 1),
(18, '原味巴旦木', '慢火轻焙，酥脆不腻的追剧搭子', 22, 45.00, 55.00, 260, 289, '/uploads/products/nuts.jpg', JSON_ARRAY(), '原味 / 250g / 每日坚果',
 '精选巴旦木，慢火轻焙，保留坚果的自然香气与酥脆口感。\n\n原味配方，不额外添加糖与香精，适合办公室小食和追剧时光。\n\n250g罐装，配有密封盖，取用方便。', 1);

-- 演示订单：动态日期让“近12个月”图表在任意日期导入后都有数据
INSERT INTO `orders`
(`id`, `order_no`, `user_id`, `total_amount`, `status`, `receiver_name`, `receiver_phone`, `receiver_address`, `remark`, `payment_time`, `shipping_time`, `complete_time`, `cancel_time`, `created_at`, `updated_at`) VALUES
(1, 'QC2026000001', 1, 497.00, 'completed', '林小晴', '13800001234', '湖北省武汉市洪山区珞喻路1037号2栋501', '', DATE_ADD(DATE_SUB(NOW(), INTERVAL 5 MONTH), INTERVAL 6 MINUTE), DATE_ADD(DATE_SUB(NOW(), INTERVAL 5 MONTH), INTERVAL 1 DAY), DATE_ADD(DATE_SUB(NOW(), INTERVAL 5 MONTH), INTERVAL 4 DAY), NULL, DATE_SUB(NOW(), INTERVAL 5 MONTH), DATE_SUB(NOW(), INTERVAL 5 MONTH)),
(2, 'QC2026000002', 2, 689.00, 'completed', '陈亦川', '13900005678', '湖北省武汉市武昌区中南路88号楚天公寓1203', '', DATE_ADD(DATE_SUB(NOW(), INTERVAL 4 MONTH), INTERVAL 8 MINUTE), DATE_ADD(DATE_SUB(NOW(), INTERVAL 4 MONTH), INTERVAL 1 DAY), DATE_ADD(DATE_SUB(NOW(), INTERVAL 4 MONTH), INTERVAL 5 DAY), NULL, DATE_SUB(NOW(), INTERVAL 4 MONTH), DATE_SUB(NOW(), INTERVAL 4 MONTH)),
(3, 'QC2026000003', 1, 528.00, 'completed', '林小晴', '13800001234', '湖北省武汉市洪山区珞喻路1037号2栋501', '', DATE_ADD(DATE_SUB(NOW(), INTERVAL 3 MONTH), INTERVAL 4 MINUTE), DATE_ADD(DATE_SUB(NOW(), INTERVAL 3 MONTH), INTERVAL 1 DAY), DATE_ADD(DATE_SUB(NOW(), INTERVAL 3 MONTH), INTERVAL 3 DAY), NULL, DATE_SUB(NOW(), INTERVAL 3 MONTH), DATE_SUB(NOW(), INTERVAL 3 MONTH)),
(4, 'QC2026000004', 2, 488.00, 'pending_receipt', '陈亦川', '13900005678', '湖北省武汉市武昌区中南路88号楚天公寓1203', '工作日白天送达即可', DATE_ADD(DATE_SUB(NOW(), INTERVAL 3 DAY), INTERVAL 6 MINUTE), DATE_SUB(NOW(), INTERVAL 1 DAY), NULL, NULL, DATE_SUB(NOW(), INTERVAL 3 DAY), DATE_SUB(NOW(), INTERVAL 1 DAY)),
(5, 'QC2026000005', 1, 298.00, 'pending_shipping', '林小晴', '13800001234', '湖北省武汉市洪山区珞喻路1037号2栋501', '请帮忙检查一下尺码', DATE_ADD(DATE_SUB(NOW(), INTERVAL 1 DAY), INTERVAL 12 MINUTE), NULL, NULL, NULL, DATE_SUB(NOW(), INTERVAL 1 DAY), DATE_ADD(DATE_SUB(NOW(), INTERVAL 1 DAY), INTERVAL 12 MINUTE)),
(6, 'QC2026000006', 2, 257.00, 'pending_payment', '陈亦川', '13900005678', '湖北省武汉市武昌区中南路88号楚天公寓1203', '', NULL, NULL, NULL, NULL, DATE_SUB(NOW(), INTERVAL 2 HOUR), DATE_SUB(NOW(), INTERVAL 2 HOUR)),
(7, 'QC2026000007', 1, 468.00, 'cancelled', '林小晴', '13800001234', '湖北省武汉市洪山区珞喻路1037号2栋501', '', NULL, NULL, NULL, DATE_SUB(NOW(), INTERVAL 5 DAY), DATE_SUB(NOW(), INTERVAL 6 DAY), DATE_SUB(NOW(), INTERVAL 5 DAY)),
(8, 'QC2026000008', 2, 218.00, 'completed', '陈亦川', '13900005678', '湖北省武汉市武昌区中南路88号楚天公寓1203', '', DATE_ADD(DATE_SUB(NOW(), INTERVAL 1 MONTH), INTERVAL 5 MINUTE), DATE_ADD(DATE_SUB(NOW(), INTERVAL 1 MONTH), INTERVAL 1 DAY), DATE_ADD(DATE_SUB(NOW(), INTERVAL 1 MONTH), INTERVAL 4 DAY), NULL, DATE_SUB(NOW(), INTERVAL 1 MONTH), DATE_SUB(NOW(), INTERVAL 1 MONTH)),
(9, 'QC2026000009', 1, 338.00, 'completed', '林小晴', '13800001234', '湖北省武汉市洪山区珞喻路1037号2栋501', '', DATE_ADD(DATE_SUB(NOW(), INTERVAL 2 MONTH), INTERVAL 5 MINUTE), DATE_ADD(DATE_SUB(NOW(), INTERVAL 2 MONTH), INTERVAL 1 DAY), DATE_ADD(DATE_SUB(NOW(), INTERVAL 2 MONTH), INTERVAL 4 DAY), NULL, DATE_SUB(NOW(), INTERVAL 2 MONTH), DATE_SUB(NOW(), INTERVAL 2 MONTH));

INSERT INTO `order_items`
(`id`, `order_id`, `product_id`, `product_name`, `product_picture`, `spec`, `price`, `quantity`, `subtotal`) VALUES
(1, 1, 1, '云感主动降噪耳机', '/uploads/products/headphones.jpg', '曜石黑 / 头戴式 / 蓝牙5.3', 399.00, 1, 399.00),
(2, 1, 7, '手作陶瓷马克杯', '/uploads/products/mug.jpg', '奶白 / 350ml / 高温釉下彩', 49.00, 2, 98.00),
(3, 2, 4, '极简方糖智能手表', '/uploads/products/smartwatch.jpg', '星光银 / 42mm / 硅胶表带', 599.00, 1, 599.00),
(4, 2, 18, '原味巴旦木', '/uploads/products/nuts.jpg', '原味 / 250g / 每日坚果', 45.00, 2, 90.00),
(5, 3, 13, '琥珀木质调香水', '/uploads/products/perfume.jpg', '琥珀木质 / 50ml / EDP', 359.00, 1, 359.00),
(6, 3, 15, '柔雾丝绒口红', '/uploads/products/lipstick.jpg', '玫瑰豆沙 / 3.5g / 哑光丝绒', 169.00, 1, 169.00),
(7, 4, 3, '律动桌面蓝牙音箱', '/uploads/products/speaker.jpg', '松石绿 / 2.0声道 / 蓝牙5.0', 329.00, 1, 329.00),
(8, 4, 5, '静音无线键盘', '/uploads/products/keyboard.jpg', '纯白 / 87键 / 2.4G+蓝牙', 159.00, 1, 159.00),
(9, 5, 10, '雾灰重磅连帽卫衣', '/uploads/products/hoodie.jpg', '雾灰 / 360g重磅 / M-L-XL', 229.00, 1, 229.00),
(10, 5, 9, '云朵针织抱枕', '/uploads/products/cushion.jpg', '奶油黄 / 45×45cm / 仿羊绒', 69.00, 1, 69.00),
(11, 6, 16, '精品烘焙咖啡豆', '/uploads/products/coffee.jpg', '中深烘焙 / 227g / 坚果可可调', 79.00, 2, 158.00),
(12, 6, 17, '高山云雾绿茶', '/uploads/products/tea.jpg', '明前嫩芽 / 100g / 清香型', 99.00, 1, 99.00),
(13, 7, 2, '轻悦真无线耳机', '/uploads/products/earbuds.jpg', '云雾白 / 入耳式 / 充电仓', 199.00, 1, 199.00),
(14, 7, 11, '城市通勤双肩包', '/uploads/products/backpack.jpg', '藏青 / 18L / 15.6英寸电脑仓', 269.00, 1, 269.00),
(15, 8, 6, '暖光阅读台灯', '/uploads/products/lamp.jpg', '雾灰 / 三档调光 / 护眼暖光', 129.00, 1, 129.00),
(16, 8, 8, '雪松香氛蜡烛', '/uploads/products/candle.jpg', '雪松苔藓 / 180g / 约燃烧35小时', 89.00, 1, 89.00),
(17, 9, 12, '轻量偏光太阳镜', '/uploads/products/sunglasses.jpg', '茶绿 / 偏光镜片 / UV400', 149.00, 1, 149.00),
(18, 9, 14, '山茶花修护精华油', '/uploads/products/serum.jpg', '山茶花籽油 / 30ml / 滴管瓶', 189.00, 1, 189.00);

SET FOREIGN_KEY_CHECKS = 1;
