"""
创建 banners 表的脚本。
"""
import asyncio
import pymysql

async def create_banners_table():
    """创建 banners 表。"""
    print("开始创建 banners 表...")

    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='123456',
            database='movie_recommendation',
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

        with connection.cursor() as cursor:
            # 创建 banners 表
            sql = """
            CREATE TABLE IF NOT EXISTS banners (
                id INT PRIMARY KEY AUTO_INCREMENT,
                movie_id INT NOT NULL,
                is_active TINYINT(1) NOT NULL DEFAULT 1,
                banner_order INT NOT NULL DEFAULT 0,
                FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE,
                UNIQUE KEY unique_movie_id (movie_id),
                KEY idx_is_active (is_active),
                KEY idx_banner_order (banner_order)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='轮播图表'
            """
            cursor.execute(sql)
            print("banners 表创建成功")

            # 检查表是否创建成功
            sql = "SHOW TABLES LIKE 'banners'"
            cursor.execute(sql)
            if cursor.fetchone():
                print("banners 表已存在")
                sql = "SHOW COLUMNS FROM banners"
                cursor.execute(sql)
                results = cursor.fetchall()
                print("banners 表结构:")
                for row in results:
                    print(f"{row['Field']} - {row['Type']}")

        connection.commit()

    except Exception as e:
        print(f"创建 banners 表失败: {str(e)}")

    finally:
        if 'connection' in locals() and connection:
            connection.close()


if __name__ == "__main__":
    asyncio.run(create_banners_table())
