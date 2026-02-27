"""
直接执行 SQL 语句删除 movies 表中的轮播图字段。
"""
import asyncio
import pymysql

async def drop_banner_fields():
    """直接使用 pymysql 执行 SQL 删除字段。"""
    print("开始从 movies 表中删除轮播图字段...")

    try:
        # 连接数据库
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='123456',
            database='movie_recommendation',
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

        with connection.cursor() as cursor:
            # 检查并删除字段
            fields_to_drop = ['is_banner', 'banner_order', 'banner_image']

            for field in fields_to_drop:
                # 检查字段是否存在
                cursor.execute(f"SHOW COLUMNS FROM movies LIKE '{field}'")
                if cursor.fetchone():
                    # 字段存在，删除
                    sql = f"ALTER TABLE movies DROP COLUMN {field}"
                    cursor.execute(sql)
                    print(f"删除 {field} 字段成功")

            # 提交
            connection.commit()

        print("轮播图字段删除成功")

    except Exception as e:
        print(f"删除轮播图字段失败: {str(e)}")

    finally:
        if 'connection' in locals() and connection:
            connection.close()

    print("\n检查 movies 表结构:")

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
            sql = "SHOW COLUMNS FROM movies"
            cursor.execute(sql)
            results = cursor.fetchall()
            for row in results:
                print(f"{row['Field']} - {row['Type']}")

    except Exception as e:
        print(f"检查表结构失败: {str(e)}")

    finally:
        if 'connection' in locals() and connection:
            connection.close()

    print("\n检查 banners 表是否存在:")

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
            sql = "SHOW TABLES LIKE 'banners'"
            cursor.execute(sql)
            if cursor.fetchone():
                print("✅ banners 表已存在")

                # 检查 banners 表结构
                sql = "SHOW COLUMNS FROM banners"
                cursor.execute(sql)
                results = cursor.fetchall()
                print("banners 表结构:")
                for row in results:
                    print(f"{row['Field']} - {row['Type']}")

            else:
                print("❌ banners 表不存在，需要创建")

    except Exception as e:
        print(f"检查 banners 表失败: {str(e)}")

    finally:
        if 'connection' in locals() and connection:
            connection.close()

async def create_banners_table():
    """创建 banners 表。"""
    print("\n开始创建 banners 表...")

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

        connection.commit()
        print("✅ banners 表创建成功")

    except Exception as e:
        print(f"❌ 创建 banners 表失败: {str(e)}")

    finally:
        if 'connection' in locals() and connection:
            connection.close()

if __name__ == "__main__":
    asyncio.run(drop_banner_fields())
    asyncio.run(create_banners_table())
