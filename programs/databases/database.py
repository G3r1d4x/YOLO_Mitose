import mysql.connector
import time
from datetime import datetime
import csv
import atexit
import ast
from pathlib import Path
import subprocess
# import os

root_path = Path('').resolve().parent.parent.parent.parent.parent
path = Path(__file__).resolve().parent.parent#.parent
programs = path/'programs/'
data_path = root_path/'mnt/mydrive/czi_detect/'

db_host = '127.0.0.1'
db_user = 'local_user'
db_port = '3306'
db_name = 'czi_imgs_tiles'

x = 0
while True:
    try:
        conn = mysql.connector.connect(
            host = db_host,
            user = db_user,
            database = db_name,
            autocommit=False,
            connection_timeout=10,
            use_pure=True)
        
        break
    except Exception:
        print('Loading ', end='')
        for x in range(16):
            print('#', end='')
            time.sleep(5)    
            if x == 15:
                break
            x += 1

        
    except mysql.connector.Error as e:
        print(e)
    
cur = conn.cursor(buffered = True)
atexit.register(lambda: (cur.close(), conn.close()))

# to save databese

def dump_db(db_name, save_name, confi, radius):
    date = datetime.today().strftime('%H%M%S')
 
    sql_name = save_name + '_' + date + '_c' + f'{confi:02}' + '_r' + f'{radius:02}'

    (data_path / 'databases').mkdir(parents=True, exist_ok=True)
    
    dump_path = data_path/(f'databases/{sql_name}.sql')
    
    query = [
            'mysqldump',
            '-h', db_host, 
            '-P', db_port, 
            '--protocol=TCP',
            '-u', db_user,
            '--no-tablespaces',
            '--result-file', str(dump_path),
            db_name]
    result = subprocess.run(query, 
                            capture_output=True, 
                            text=True)
    if result.returncode != 0:
        raise RuntimeError(f'mysqldump failed: {result.stderr}')
    
    return dump_path

# to read sql

def load_db(dump_path):
    with open(dump_path, 'r') as f:
        result = subprocess.run(
            ['mysql', '-h', db_host, '-P', db_port, '--protocol=TCP', '-u', db_user, db_name],
            stdin=f,
            capture_output=True,
            text=True)
    if result.returncode != 0:
        raise RuntimeError(f'mysql load failed: {result.stderr}')

def connect_db():
    conn = mysql.connector.connect(
        	host = db_host,
        user = db_user,
        database = db_name,   # <-- this makes it the active database
        autocommit=False,
        connection_timeout=10,
        use_pure=True)
    cur = conn.cursor(buffered=True)
    return conn, cur

def recreate_db(db_name):
    subprocess.run(
        ['mysql', '-h', db_host, '-P', db_port, '--protocol=TCP', '-u', db_user,
         '-e', f'DROP DATABASE IF EXISTS `{db_name}`; CREATE DATABASE `{db_name}`;'],
        check=True)
    
def reload_db(sql_name):
    global conn, cur
    try:
        cur.close()
        conn.close()
    except Exception:
        pass
    dump_path = data_path/(f'databases/{sql_name}.sql')
    conn, cur = connect_db()
    recreate_db(db_name)
    load_db(dump_path)
    return conn, cur

def close_db(db_name, save_name, confi, radius):
    dump_db(db_name, save_name, confi, radius)
    reset_tables()
    

# add as buttons/search
# add above input



def drop_table(table_name):
    cur.execute(f'DROP TABLE IF EXISTS {table_name}')
    conn.commit()
    return
    
def reset_tables():
    for table_name in ['timeseries', 'points', 'tiles', 'images', 'czis']:
        drop_table(table_name)
    return

def all_db_csv(save_path):
    czi_csv(save_path)
    imgs_csv(save_path)
    tiles_csv(save_path)
    points_csv(save_path)



#%% for czis

def get_metadata(czi_here):
    czi_meta = czi_here.meta
    
    date_time = czi_meta.find('.//AcquisitionDateAndTime').text
    day_time = date_time.split('T')
    day = day_time[0]
    h_min_s = day_time[1][:-1]
    
    frame_time = czi_meta.find('.//FrameTime').text
    frametime = float(frame_time)
    
    px_time = czi_meta.find('.//PixelTime').text
    pxtime = float(px_time)
    
    px_dist = czi_meta.find('.//CameraPixelDistance').text
    px_dist = px_dist.split(',')
    px_dist_x = float(px_dist[0])
    px_dist_y = float(px_dist[1])
    
    size_x = int(czi_meta.find('.//SizeX').text)
    size_y = int(czi_meta.find('.//SizeY').text)
    num_channels = int(czi_meta.find('.//SizeC').text)
    num_slides = int(czi_meta.find('.//SizeT').text)
    
    duration = frametime * num_slides
    
    return(num_channels, num_slides, duration, size_x, size_y, px_dist_x, px_dist_y, frametime, pxtime, day, h_min_s)


def new_czi(czi_name, czi_here):     
    num_channels, num_slides, duration, size_x, size_y, px_dist_x, px_dist_y, frametime, pxtime, day, h_min_s = get_metadata(czi_here)
    cur.execute('''
    CREATE TABLE IF NOT EXISTS czis (
    	czi_id INT AUTO_INCREMENT PRIMARY KEY,
    	czi_name VARCHAR(255) UNIQUE,
    	num_channels INT,
    	num_slides INT,
    duration FLOAT,
    	size_x INT,
    	size_y INT,
    	px_dist_x FLOAT,
    	px_dist_y FLOAT,
    	frametime FLOAT,
    	pxtime FLOAT,
    	day VARCHAR(255),
    	h_min_s VARCHAR(255)
    )
    ''')
    conn.commit()
    cur.execute("SELECT czi_id FROM czis WHERE czi_name=%s", (czi_name,))
    row = cur.fetchone()
    if row is None:
        cur.execute("""INSERT INTO czis 
                    (czi_name, num_channels, num_slides, duration, size_x, size_y, 
                     px_dist_x, px_dist_y, frametime, pxtime, day, h_min_s) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""", 
                    (czi_name, num_channels, num_slides, duration, size_x, size_y, px_dist_x, px_dist_y, float(frametime), float(pxtime), day, h_min_s))

def set_czi_name(czi_id, name):
    cur.execute("UPDATE czis SET czi_name=%s WHERE czi_id=%s", (name, czi_id))
    conn.commit()


def get_czis_id(czi_name):      # czi_name is from choose_czi
    cur.execute("SELECT czi_id FROM czis WHERE czi_name=%s", (czi_name, ))
    conn.commit()
    result = cur.fetchall()
    return int(result[0][0])
    
def czi_frametime(czi_name):
    cur.execute("SELECT frametime FROM czis WHERE czi_name=%s", (czi_name, ))
    conn.commit()
    result = cur.fetchall()
    return result[0][0]


def look_czis_list():
    try:
        cur.execute("SELECT * FROM czis ORDER BY czi_id ASC")
        result = cur.fetchall()
        print('id, name, channels, slides, duration, sizes, sizes pixel, frametime, px time, day, time on day')
        for row in result:
            print(row)
        conn.commit()
    except:
        print('Not in database')
        
def return_czis_list():
    try:
        cur.execute("SELECT * FROM czis ORDER BY czi_id ASC")
        result = cur.fetchall()
        return(result)
        conn.commit()
    except:
        print('Not in database')
    
def return_czis_names():
    try:
        cur.execute("SELECT czi_name FROM czis ORDER BY czi_id ASC")
        result = cur.fetchall()
        return(result)
        conn.commit()
    except:
        print('Not in database')

def czi_csv(save_path):
    try:
        cur.execute("SELECT * FROM czis")
        with open(save_path/'czis.csv', 'w', newline = '', encoding = 'utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([col[0] for col in cur.description])
            writer.writerows(cur.fetchall())
    except:
        print('Not in database')

def choose_czi():
    try:
        cur.execute("SELECT czi_name FROM czis ORDER BY czi_id ASC")        # benötigt vorher bereits ein new_czi
        conn.commit()
        result = cur.fetchall()
        
        for (i, row) in enumerate(result, start=1):
            print(i, row[0])
        
        n = int(input('Which czi-file? '))
        
        return(result[n-1][0])          # returns name in str
    except:
        print('Not in database')


#%% for images


def new_img(img_name, channel, timepoint, czi_name, czi_id):
    czi_name = str(czi_name)
    img_name = str(img_name)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS images (
        img_id INT AUTO_INCREMENT PRIMARY KEY,
        img_name VARCHAR(255),
        timepoint INT,
        czi_id INT,
        czi_name VARCHAR(255),
        channel INT,
        CONSTRAINT img_once UNIQUE (czi_id, channel, img_name),
        FOREIGN KEY (czi_id) REFERENCES czis(czi_id)
    )
    """)
    conn.commit()   # UNIQUE (img_name, channel, czi_name),
    cur.execute("SELECT img_id FROM images WHERE img_name = %s AND channel = %s AND czi_id = %s", (img_name, channel, czi_id))
    row = cur.fetchone()
    if row is None:
        cur.execute("""INSERT INTO images (img_name, 
                    channel, 
                    timepoint,
                    czi_name, 
                    czi_id) 
                    VALUES (%s, %s, %s, %s, %s)""", (str(img_name), int(channel), float(timepoint), str(czi_name), str(czi_id)))
        conn.commit()
        img_id = cur.lastrowid
    else:
        img_id = row[0]
    return(img_id)


def set_img_name(img_id, name):
    cur.execute("UPDATE images SET img_name=%s WHERE img_id=%s", (name, img_id))
    conn.commit()

def set_img_channel(img_id, channel):
    cur.execute("UPDATE images SET channel=%s WHERE img_id=%s", (channel, img_id))
    conn.commit()

def set_img_czi(img_id, czi_id):                     # tile part of image
    cur.execute("UPDATE images SET czi_id=%s WHERE img_id=%s", (czi_id, img_id))
    conn.commit()

def set_img_czi_name(img_id, czi_name):                     # tile part of image
    cur.execute("UPDATE images SET czi_name=%s WHERE img_id=%s", (czi_name, img_id))
    conn.commit()

def look_imgs_list():
    try:
        cur.execute("SELECT * FROM images ORDER BY img_id ASC")
        result = cur.fetchall()
        print('id, name, timepoint, czi_id, czi_name, channel')
        for row in result:
            print(row)
        conn.commit()
    except:
        print('Not in database')
    
def return_imgs_list():
    try:
        cur.execute("SELECT * FROM images ORDER BY img_id ASC")
        result = cur.fetchall()
        return(result)
        conn.commit()
    except:
        print('Not in database')

def imgs_csv(save_path):
    try:
        cur.execute("SELECT * FROM images")
        with open(save_path/'images.csv', 'w', newline = '', encoding = 'utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([col[0] for col in cur.description])
            writer.writerows(cur.fetchall())
    except:
        print('Not in database')
        
# to take specific imgs for rgb and so
# SELECT FROM WHERE UNIQUE
# https://www.sqlitetutorial.net/sqlite-where/

def choose_img():
    try:
        cur.execute("SELECT czi_name, channel, img_name FROM images")
        conn.commit()
        result = cur.fetchall()
        print('number   czi   channel   image') 
        for (i, row) in enumerate(result, start=1):
            print(i, row[0], row[1], row[2])
        n = int(input('Which image file? '))    
        img_tupel = result[n-1]	# tupel 
        czi_here = img_tupel[0]
        channel_here = img_tupel[1]
        img_name_here = img_tupel[2]
        return czi_here, channel_here, img_name_here
    except:
        print('Not in database')

def choose_img_id():
    try:
        czi_here = choose_czi()
        channel = int(input('Which channel? '))
        cur.execute("""SELECT img_name FROM images
                    WHERE czi_name=%s AND
                    channel=%s """,
                    (czi_here, channel))
        conn.commit()
        result = cur.fetchall()
        print('number   czi   channel   image') 
        for (i, row) in enumerate(result, start=1):
            print(i, czi_here, channel, row[0])
        n = int(input('Which image file? '))
        return(n)
    except:
        print('Not in database')


def take_img(img_here):             # img_here = choose_img = tuple
    try:
        czi_name = img_here[0]
        channel = img_here[1]
        img_name = img_here[2]
        cur.execute("""SELECT * FROM images
                    WHERE czi_name=%s AND
                    channel=%s AND
                    img_name=%s """,
                    (czi_name, channel, img_name))
        conn.commit()
        results = cur.fetchall()
        return results
    except:
        print('Not in database')
    

def get_img_id(img_here):           # img_here = choose_img = tuple
    try:
    	czi_name = img_here[0]
    	channel = img_here[1]
    	img_name = img_here[2]
    	cur.execute("""SELECT img_id FROM images
                    WHERE czi_name=%s AND
                    channel=%s AND
                    img_name=%s """,
                    (czi_name, channel, img_name))
    	conn.commit()
    	results = cur.fetchone()
    	return results[0]
    except:
        print('Not in database')
        
def get_img_name(img_id):           # img_here = choose_img = tuple
    try:
        cur.execute("""SELECT img_name FROM images
                    WHERE img_id = %s """, (img_id, ))
        conn.commit()
        results = cur.fetchall()
        return results[0][0]
    except:
        print('Not in database')

def get_img_channel(img_id):           # img_here = choose_img = tuple
    try:
        cur.execute("""SELECT channel FROM images
                    WHERE img_id = %s """, (img_id, ))
        conn.commit()
        results = cur.fetchall()
        return results[0][0]
    except:
        print('Not in database')

def get_img_time(img_id):           # img_here = choose_img = tuple
    try:
        cur.execute("""SELECT timepoint FROM images
                    WHERE img_id = %s """, (img_id, ))
        conn.commit()
        results = cur.fetchall()
        timepoint = (results[0][0] + 1)
        timepoint = int(timepoint)
        return timepoint
    except:
        print('Not in database')
    
def img_ids_by_czi(czi_name):
    try:
        query = """
            SELECT img_id
            FROM images
            WHERE czi_name = %s;
        """
        cur.execute(query, (czi_name,))
        rows = list(cur.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        clean_rows = []
        for l in rows:
            clean_rows.append(l[0])
        conn.commit()
        return clean_rows
    except:
        print('Not in database')

def img_ids_by_channel(czi_name, read_channel):
    try:
        query = """
            SELECT img_id
            FROM images
            WHERE czi_name = %s AND channel = %s;
        """
        cur.execute(query, (czi_name, read_channel))
        rows = list(cur.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        clean_rows = []
        for l in rows:
            clean_rows.append(l[0])
        conn.commit()
        return clean_rows
    except:
        print('Not in database')

def img_id_by_channel_time(czi_name, channel_name, timepoint):
    try:
        query = """
            SELECT img_id
            FROM images
            WHERE czi_name = %s AND channel = %s AND timepoint = %s;
        """
        cur.execute(query, (czi_name, channel_name, timepoint))
        rows = list(cur.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        clean_rows = []
        for l in rows:
            clean_rows.append(l[0])
        id_here = clean_rows[0]-1
        return(id_here)
    except:
        print('Not in database')

# def img_id_look_channel(czi_name, look_channel, timepoint):
#     query = """
#         SELECT img_id
#         FROM images
#         WHERE czi_name = %s AND channel = %s AND timepoint = %s;
#     """
#     cur.execute(query, (czi_name, look_channel, timepoint))
#     rows = list(cur.fetchall())         # list of tupels
#     rows.sort()                     # sorts by x
#     clean_rows = []
#     for l in rows:
#         clean_rows.append(l[0])
#     id_here = clean_rows[0]-1
#     return(id_here)


def coords_by_image(czi_name, read_channel):
    try:
        img_ids = img_ids_by_channel(czi_name, read_channel)
        coords_by_ids = []
        for idi in img_ids:
            coords_by_ids.append(coords_from_image(idi))
        return coords_by_ids
    except:
        print('Not in database')
    

def img_names_by_czi(czi_name, read_channel):
    query = """
        SELECT img_name
        FROM images i
        WHERE czi_name = %s AND channel = %s;
    """
    try:
        cur.execute(query, (czi_name, read_channel))
        rows = list(cur.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        conn.commit()
        return rows
    except:
        print('Not in database')
        

#%% for tiles


def new_tile(tile_name, x0, y0, channel, img_id): 
    cur.execute("""
    CREATE TABLE IF NOT EXISTS tiles (
        tile_id INT AUTO_INCREMENT PRIMARY KEY,
        tile_name VARCHAR(255),
        x0 INT,
        y0 INT,
        channel INT,
        img_id INT,
        CONSTRAINT tile_once UNIQUE (img_id, tile_name, channel),
        FOREIGN KEY (img_id) REFERENCES images(img_id)
    )
    """)
    conn.commit()
    cur.execute("SELECT tile_id FROM tiles WHERE tile_name = %s AND channel = %s AND img_id = %s", (tile_name, channel, img_id))
    row = cur.fetchone()
    if row is None:
        cur.execute("""INSERT INTO tiles (tile_name, 
                    x0, 
                    y0, 
                    channel, 
                    img_id) 
                    VALUES (%s, %s, %s, %s, %s)""", (str(tile_name), x0, y0, channel, img_id))
        conn.commit()
        tile_id = cur.lastrowid
    else:
        tile_id = row[0]
    return(tile_id)

    
    return cur.lastrowid

def set_x_tile(tile_id, x0):          # maybe add to create new
    cur.execute("UPDATE tiles SET x0=%s WHERE tile_id=%s", (x0, tile_id))
    conn.commit()

def set_y_tile(tile_id, y0):          # maybe add to create new
    cur.execute("UPDATE tiles SET y0=%s WHERE tile_id=%s", (y0, tile_id))
    conn.commit()

def set_tilename(tile_id, name):
    cur.execute("UPDATE tiles SET tile_name=%s WHERE tile_id=%s", (name, tile_id))
    conn.commit()

def set_tile_img(tile_id, img_id):                     # tile part of image
    cur.execute("UPDATE tiles SET img_id=%s WHERE tile_id=%s", (img_id, tile_id))
    conn.commit()

def look_tiles_list():
    try:
        cur.execute("SELECT * FROM tiles ORDER BY img_id ASC")
        conn.commit()
        result = cur.fetchall()
        print('id, x0, y0, name, img')
        for row in result:
            print(row)
    except:
        print('Not in database')

def return_tiles_list():
    try:
        cur.execute("SELECT * FROM tiles ORDER BY img_id ASC")
        result = cur.fetchall()
        return(result)
        conn.commit()
    except:
        print('Not in database')
   
def tiles_csv(save_path):
    try:
        cur.execute("SELECT * FROM tiles")
        with open(save_path/'tiles.csv', 'w', newline = '', encoding = 'utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([col[0] for col in cur.description])
            writer.writerows(cur.fetchall())
    except:
        print('Not in database')
# functions

def get_tile_id(tile_name, img_id, channel):
    try:
        query = """
            SELECT t.tile_id                      
            FROM tiles t
            JOIN images i ON i.img_id = t.img_id
            WHERE t.tile_name = %s AND t.img_id = %s AND i.channel = %s;
        """
        cur.execute(query, (tile_name, img_id, channel))
        conn.commit()
        tile_id = cur.fetchall()
        return tile_id[0][0]
    except:
        print('Not in database')
    
# coords from tile from spec image
def get_coords_from_image_tile(tile_name, img_id):          # gives x0, y0
    try:
        query = """
            SELECT t.x0, t.y0
            FROM tiles t
            JOIN images i ON i.img_id = t.img_id
            WHERE t.tile_name = %s AND i.img_id = %s;
        """
        cur.execute(query, (tile_name, img_id))
        conn.commit()
        xy = cur.fetchall()
        return xy#[0]
    except:
        print('Not in database')

# gives all tiles of image in list
def get_tiles_from_image(img_id):          # works, gives names in list
    try:
        query = """
            SELECT t.tile_name                      
            FROM tiles t
            JOIN images i ON t.img_id = i.img_id
            WHERE i.img_id = %s;
        """
        cur.execute(query, (img_id,))
        conn.commit()
        rows = cur.fetchall()
        
        # Return just the filenames as a list
        return [row[0] for row in rows]
    except:
        print('Not in database')

def get_tile_id_from_img_part(img_id, x0, y0):
    try:
        query = """
            SELECT t.tile_id                     
            FROM tiles t
            JOIN images i ON t.img_id = i.img_id
            WHERE i.img_id = %s AND t.x0 = %i AND t.x0 = %i;
        """
        cur.execute(query, (img_id,))
        conn.commit()
        tile_id_here = cur.fetchall()
        return tile_id_here
    except:
        print('Not in database')

# combined functions
# all tile coords of img
def get_tile_coords_from_image(img_id):
    try:
        img_tile_list = get_tiles_from_image(img_id)       # needs img_id
        tile_coords_list = []
        for tile in img_tile_list:
            tile_coords_list.append([tile, get_coords_from_image_tile(tile, img_id)])
        return tile_coords_list
    except:
        print('Not in database')


def get_tile_coords(img_id):
    try:
        query = """
            SELECT x0, y0
            FROM tiles t
            WHERE img_id = %s;
        """
        cur.execute(query, (img_id,))
        conn.commit()
        xy = cur.fetchall()
        return xy
    except:
        print('Not in database')


#%% for points

# 18.03.2026

def new_point(img_id, coords, point_type, czi_name, modelname, confidence):          # tupel from get_coords()
    xp = coords[0]
    yp = coords[1]
    cur.execute("""
    CREATE TABLE IF NOT EXISTS points (
        point_id INT AUTO_INCREMENT PRIMARY KEY,
        point_type VARCHAR(255),
        czi_name VARCHAR(255),
        xp INT,
        yp INT,
        img_id INT,
        timepoint INT,
        model VARCHAR(255),
        confidence INT,
        rating INT,
        CONSTRAINT point_once UNIQUE (img_id, xp, yp),
        FOREIGN KEY (img_id) REFERENCES images(img_id))""")
    conn.commit()
    cur.execute("SELECT point_id FROM points WHERE xp = %s AND yp = %s AND img_id = %s AND czi_name = %s", (xp, yp, img_id, czi_name))
    timepoint = get_img_time(img_id)
    row = cur.fetchone()
    if row is None:
        cur.execute("""INSERT INTO points (xp, 
                    yp, 
                    img_id, 
                    point_type,
                    czi_name,
                    timepoint,
                    model,
                    confidence,
                    rating) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""", (xp, yp, img_id, point_type, czi_name, timepoint, modelname, confidence, 0))
        conn.commit()
        point_id = cur.lastrowid
    else:
        point_id = row[0]
    return(point_id)

def create_table_points():
    cur.execute("""
    CREATE TABLE IF NOT EXISTS points (
        point_id INT AUTO_INCREMENT PRIMARY KEY,
        point_type VARCHAR(255),
        czi_name VARCHAR(255),
        xp INT,
        yp INT,
        img_id INT,
        timepoint INT,
        model VARCHAR(255),
        confidence FLOAT,
        rating INT,
        CONSTRAINT point_once UNIQUE (img_id, xp, yp),
        FOREIGN KEY (img_id) REFERENCES images(img_id))""")
    conn.commit()

def set_x_point(point_id, xp):          # maybe add to create new
    cur.execute("UPDATE points SET xp=%s WHERE point_id=%s", (xp, point_id))
    conn.commit()

def set_y_point(point_id, yp):          # maybe add to create new
    cur.execute("UPDATE points SET yp=%s WHERE point_id=%s", (yp, point_id))
    conn.commit()

def set_type_point(point_id, point_type):          # maybe add to create new, only mitosis or
    cur.execute("UPDATE points SET point_type=%s WHERE point_id=%s", (point_type, point_id))
    conn.commit()

def set_point_img(point_id, img_id):                     # tile part of image
    cur.execute("UPDATE points SET img_id=%s WHERE point_id=%s", (img_id, point_id))
    conn.commit()

def set_point_rating(point_id, rate):          # maybe add to create new, only mitosis or
    cur.execute("UPDATE points SET rating=%s WHERE point_id=%s", (rate, point_id))
    conn.commit()

def get_csv_point_list(czi_name):
    query = """
        SELECT point_id
        FROM points
        WHERE czi_name = %s"""
    cur.execute(query, (czi_name,))
    rows = list(cur.fetchall())         # list of tupels
    rows.sort() 
    point_list = []
    for r in rows:
        point_list.append(r[0])
    return(point_list)

def get_point_id(coord, img_id):
    try:
        query = """
            SELECT p.point_id
            FROM points p
            JOIN images i ON p.img_id = i.img_id
            WHERE p.xp = %s AND p.yp = %s AND p.img_id = %s;
        """
        cur.execute(query, (int(coord[0]), int(coord[1]), int(img_id)))
        result = cur.fetchall()
        conn.commit()
        return result[0][0]
    except:
        print('Not in database')
    
def coords_of_point(point_id):
    try:
        query = """
            SELECT xp, yp
            FROM points
            WHERE point_id = %s;
        """
        cur.execute(query, (point_id,))
        rows = list(cur.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        rows_once = list(dict.fromkeys(rows))[0]
        conn.commit()
        return rows_once
    except:
        print('Not in database')

def coords_from_image(img_id):
    try:
        query = """
            SELECT p.xp, p.yp
            FROM points p
            JOIN images i ON p.img_id = i.img_id
            WHERE i.img_id = %s;
        """
        cur.execute(query, (img_id,))
        rows = list(cur.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        rows_once = list(dict.fromkeys(rows))
        conn.commit()
        return rows_once
    except:
        print('Not in database')
        
def img_of_point(point_id):
    try:
        query = """
            SELECT i.img_id
            FROM points
            WHERE point_id = %s;
        """
        cur.execute(query, (point_id,))
        result = cur.fetchall()[0][0]
        conn.commit()
        return result
    except:
        print('Not in database')


def coords_from_czi(czi_name):
    try:
        czi_coords = []
        img_ids = img_ids_by_czi(czi_name)
        for img_id in img_ids:
            i = img_id[0]
            cs = coords_from_image(i)
            czi_coords.append(cs)
        
        return(czi_coords)
    except:
        print('Not in database')

    
def look_img_points(img_id):
    print(coords_from_image(img_id))


# def time_of_point(coords, img_id):
    

def point_type_list():
    cur.execute("SELECT DISTINCT point_type FROM points")
    try:
        types = list(cur.fetchall())
        types.insert(0, 'all')
        conn.commit()
        return types
    except:
        print('Not in database')
    

def points_by_type(label):
    try:
        query = """
            SELECT czi_name, img_id, xp, yp
            WHERE point_type = %s
            ORDER BY img_id ASC;
        """
        cur.execute(query, (str(label),))
        rows = list(cur.fetchall())         # list of tupels
        rows = sorted(rows, key = lambda x: x[1])                     # sorts by img_id
        conn.commit()
        return rows
    except:
        print('Not in database')
    

def type_of_coord(coord, img_id):
    try:
        query = """
            SELECT point_type
            FROM points 
            WHERE xp = %s AND yp = %s AND img_id = %s;
        """
        cur.execute(query, (int(coord[0]), int(coord[1]), int(img_id)))
        result = cur.fetchall()[0][0]
        conn.commit()
        return result
    except:
        print('Not in database')

def type_of_point(point_id):
    try:
        query = """
            SELECT point_type
            FROM points 
            WHERE point_id = %s;
        """
        cur.execute(query, (point_id,))
        result = cur.fetchall()[0][0]
        conn.commit()
        return result
    except:
        print('Not in database')

def time_of_point(point_id):
    try:
        query = """
            SELECT timepoint
            FROM points 
            WHERE point_id = %s;
        """
        cur.execute(query, (point_id,))
        result = cur.fetchall()[0][0]
        conn.commit()
        return result
    except:
        print('Not in database')

def points_in_img(img_id):
    try:
        query = """
            SELECT xp, yp
            FROM points
            WHERE img_id = %s;
        """
        cur.execute(query, (img_id,))
        rows = list(cur.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        conn.commit()
        return rows
    except:
        print('Not in database')
    
def confi_of_point(coord, img_id):
    try:
        query = """
                SELECT confidence
                FROM points
                WHERE img_id = %s AND xp = %s AND yp = %s;
            """
        cur.execute(query, (img_id, int(coord[0]), int(coord[1])))
        confi = cur.fetchall()[0][0]
        conn.commit()
        return(confi)
    except:
        print('Not in database')
    
def rating_of_coord(coord, img_id):
    try:
        query = """
                SELECT rating
                FROM points
                WHERE img_id = %s AND xp = %s AND yp = %s;
            """
        cur.execute(query, (img_id, int(coord[0]), int(coord[1])))
        rate = cur.fetchall()[0][0]
        conn.commit()
        return(rate)
    except:
        print('Not in database')

def rating_of_point(point_id):
    try:
        query = """
            SELECT rating
            FROM points 
            WHERE point_id = %s;
        """
        cur.execute(query, (point_id,))
        result = cur.fetchall()[0][0]
        conn.commit()
        return result
    except:
        print('Not in database')

def points_if_confi(czi_name, confi_min, confi_max, read_channel):
    try:
        good_points = []
        img_ids = img_ids_by_channel(czi_name, read_channel)
        for i_id in img_ids:
            coords = coords_from_image(i_id)
            for c in coords:
                conf = confi_of_point(c, i_id)
                if conf >= confi_min and conf <= confi_max:
                    good_points.append([c, conf])
        
        return(good_points)
    except:
        print('Not in database')
    

def points_good_as(czi_name, rating):
    try:
        query = """SELECT xp, yp, timepoint
                    FROM points
                    WHERE czi_name = %s AND rating >= %s
            """
        cur.execute(query, (czi_name, rating))
        rows = list(cur.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        rows_once = list(dict.fromkeys(rows))
        conn.commit()
        rows_once.insert(0, ' x ,  y , time')
        return rows_once
    except:
        print('Not in database')

def points_good_img(img_id, rating):
    try:
        query = """SELECT xp, yp
                    FROM points
                    WHERE img_id = %s AND rating >= %s
            """
        cur.execute(query, (img_id, rating))
        rows = list(cur.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        rows_once = list(dict.fromkeys(rows))
        conn.commit()
        return rows_once
    except:
        print('Not in database')


def time_of_event(coord, czi_name):
    try:
        query = """
                SELECT timepoint
                FROM points
                WHERE czi_name = %s AND xp = %s AND yp = %s;
            """
        cur.execute(query, (czi_name, int(coord[0]), int(coord[1])))
        timepoint = cur.fetchall()[0][0]
        conn.commit()
        return(timepoint)
    except:
        print('Not in database')


def img_id_of_event(coord, czi_name):
    try:
        query = """
                SELECT img_id
                FROM points
                WHERE czi_name = %s AND xp = %s AND yp = %s;
            """
        cur.execute(query, (czi_name, int(coord[0]), int(coord[1])))
        img_id = cur.fetchall()[0][0]
        conn.commit()
        return(img_id)
    except:
        print('Not in database')


def points_for_list(czi_name):
    query = """SELECT timepoint 
                FROM points
                WHERE czi_name = %s"""
    cur.execute(query, (czi_name,))
    times = cur.fetchall()
    query = """SELECT xp, yp 
                FROM points
                WHERE czi_name = %s"""
    cur.execute(query, (czi_name,))
    coordis = cur.fetchall()
    query = """SELECT point_type, confidence 
                FROM points
                WHERE czi_name = %s """
    cur.execute(query, (czi_name,))
    ids = cur.fetchall()
    query = """SELECT rating 
                FROM points
                WHERE czi_name = %s"""
    cur.execute(query, (czi_name,))
    rates = cur.fetchall()
    x_coords = []
    y_coords = []
    for c in coordis:
    	x_coords.append(c[0])
    	y_coords.append(c[1]) 
    
    all_points = []
    for i in range(len(ids)):
        full_point = [czi_name] + list(times[i]) + list([x_coords[i]]) + list([y_coords[i]]) + list(ids[i]) + list(rates[i])
        all_points.append(list(full_point))
    return(all_points)


def points_for_event(czi_name):
    try:
        query = """SELECT point_id 
                    FROM points
                    WHERE czi_name = %s"""
        cur.execute(query, (czi_name,))
        ids = cur.fetchall()
        query = """SELECT timepoint 
                    FROM points
                    WHERE czi_name = %s"""
        cur.execute(query, (czi_name,))
        frames = cur.fetchall()
        query = """SELECT xp, yp 
                    FROM points
                    WHERE czi_name = %s"""
        cur.execute(query, (czi_name,))
        coordis = cur.fetchall()
        query = """SELECT point_type, confidence 
                    FROM points
                    WHERE czi_name = %s """
        cur.execute(query, (czi_name,))
        stats = cur.fetchall()
        query = """SELECT rating 
                    FROM points
                    WHERE czi_name = %s"""
        cur.execute(query, (czi_name,))
        rates = cur.fetchall()
        x_coords = []
        y_coords = []
        for c in coordis:
        	x_coords.append(c[0])
        	y_coords.append(c[1]) 
        
        event_ids = []
        all_points = []
        for i in range(len(ids)):
            event_id = ids[i][0]
            event_ids.append(event_id)
            full_point = list([ids[i][0]]) + list([x_coords[i]]) + list([y_coords[i]]) + list(frames[i]) + list(stats[i]) + list(rates[i]) 
            all_points.append(list(full_point))
        return(event_ids, all_points)
    except:
        print('Not in database')


def look_points_list():
    try:
        cur.execute("SELECT * FROM points")
        result = cur.fetchall()
        conn.commit()
        print('id, type, x, y, img_id, time, model, confidence, rating')
        for row in result:
            print(row)
    except:
        print('Not in database')
        
def return_points_list():
    try:
        cur.execute("SELECT * FROM points")
        result = cur.fetchall()
        conn.commit()
        return(result)
    except:
        print('Not in database')


def points_csv(save_path):
    try:
        cur.execute("SELECT * FROM points")
        with open(save_path/'points.csv', 'w', newline = '', encoding = 'utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([col[0] for col in cur.description])
            writer.writerows(cur.fetchall())
    except:
        print('Not in database')
# get type from coords

# number from img

# maybe in 05_coords


#%% for timeseries

def new_timeseries(img_id, coords, series, czi_name, channel_name):
    xp = coords[0]
    yp = coords[1]
    cur.execute("""
    CREATE TABLE IF NOT EXISTS timeseries (
        series_id INT AUTO_INCREMENT PRIMARY KEY,
        czi_name VARCHAR(255), 
        channel_name INT,
        img_id INT,
        xp INT,
        yp INT,
        series JSON,
        FOREIGN KEY (img_id) REFERENCES images(img_id))""")
    conn.commit()
    cur.execute("SELECT series_id FROM timeseries WHERE xp = %s AND yp = %s AND img_id = %s AND czi_name = %s AND channel_name = %s", (xp, yp, img_id, czi_name, channel_name))
    row = cur.fetchone()
    if row is None:
        cur.execute("""INSERT INTO timeseries (xp, 
                    yp, 
                    img_id, 
                    series, 
                    czi_name,
                    channel_name) 
                    VALUES (%s, %s, %s, %s, %s, %s)""", (xp, yp, img_id, series, czi_name, channel_name))
        conn.commit()
        series_id = cur.lastrowid
    else:
        series_id = row[0]
    return(series_id)



def series_from_czi(czi_name):
    try:
        query = """
            SELECT series
            FROM timeseries
            WHERE czi_name = %s;
        """
        cur.execute(query, (czi_name, ))
        rows = list(cur.fetchall())     
        rows.sort()                     
        clean_rows = []
        for l in rows:
            int_row = ast.literal_eval(l[0])
            clean_rows.append(int_row)     
        conn.commit()
        return clean_rows
    except:
        print('Not in database')
    
def series_from_channel(czi_name, channel):
    try:
        query = """
            SELECT series
            FROM timeseries
            WHERE czi_name = %s AND channel_name = %s;
        """
        cur.execute(query, (czi_name, channel))
        rows = list(cur.fetchall())     
        rows.sort()                     
        clean_rows = []
        for l in rows:
            int_row = ast.literal_eval(l[0])
            clean_rows.append(int_row)     
        conn.commit()
        return clean_rows
    except:
        print('Not in database')

def series_from_img(img_id):
    try:
        query = """
            SELECT series
            FROM timeseries
            WHERE img_id = %s;
        """
        cur.execute(query, (img_id, ))
        rows = list(cur.fetchall())      
        rows.sort()  
        clean_rows = []
        for l in rows:
            int_row = ast.literal_eval(l[0])
            clean_rows.append(int_row)                   
        conn.commit()
        return clean_rows
    except:
        print('Not in database')

def series_from_here(coord, img_id):
    try:
        query = """
            SELECT s.series
            FROM timeseries s
            JOIN images i ON s.img_id = i.img_id
            WHERE s.xp = %s AND s.yp = %s AND s.img_id = %s;
        """
        cur.execute(query, (int(coord[0]), int(coord[1]), int(img_id)))
        row = list(cur.fetchall())      
        row.sort()  
        clean_row = []
        for l in row:
            clean_row = ast.literal_eval(l[0])                 
        conn.commit()
        return clean_row
    except:
        print('Not in database')

def look_series_list():
    try:
        cur.execute("SELECT * FROM timeseries")
        conn.commit()
        result = cur.fetchall()
        for row in result:
            print('id, czi, channel, img_id, x, y, series')
            print(row)
    except:
        print('Not in database')
        
def return_series_list():
    cur.execute("SELECT * FROM timeseries")
    result = cur.fetchall()
    return(result)
    conn.commit()








#%% GUI own conn / cur


def new_czi_gui(czi_name, czi_here, conn_here, cur_here):     
    num_channels, num_slides, duration, size_x, size_y, px_dist_x, px_dist_y, frametime, pxtime, day, h_min_s = get_metadata(czi_here)
    cur.execute('''
    CREATE TABLE IF NOT EXISTS czis (
    	czi_id INT AUTO_INCREMENT PRIMARY KEY,
    	czi_name VARCHAR(255) UNIQUE,
    	num_channels INT,
    	num_slides INT,
    duration FLOAT,
    	size_x INT,
    	size_y INT,
    	px_dist_x FLOAT,
    	px_dist_y FLOAT,
    	frametime FLOAT,
    	pxtime FLOAT,
    	day VARCHAR(255),
    	h_min_s VARCHAR(255)
    )
    ''')
    conn_here.commit()
    cur_here.execute("SELECT czi_id FROM czis WHERE czi_name=%s", (czi_name,))
    row = cur.fetchone()
    if row is None:
        cur_here.execute("""INSERT INTO czis 
                    (czi_name, num_channels, num_slides, duration, size_x, size_y, 
                     px_dist_x, px_dist_y, frametime, pxtime, day, h_min_s) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""", 
                    (czi_name, num_channels, num_slides, duration, size_x, size_y, px_dist_x, px_dist_y, float(frametime), float(pxtime), day, h_min_s))

def img_names_by_czi_gui(czi_name, read_channel, conn_here, cur_here):
    try:
        query = """
            SELECT img_name
            FROM images i
            WHERE czi_name = %s AND channel = %s;
        """
        cur_here.execute(query, (czi_name, read_channel))
        rows = list(cur_here.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        conn_here.commit()
        return rows
    except:
        print('Not in database')

def get_img_id_gui(img_here, conn_here, cur_here):           # img_here = choose_img = tuple
    try:
        czi_name = img_here[0]
        channel = img_here[1]
        img_name = img_here[2]
        cur_here.execute("""SELECT img_id FROM images
                    WHERE czi_name=%s AND
                    channel=%s AND
                    img_name=%s """,
                    (czi_name, channel, img_name))
        conn_here.commit()
        results = cur_here.fetchone()
        return results[0]
    except:
        print('Not in database')

def get_img_channel_gui(img_id, conn_here, cur_here):           # img_here = choose_img = tuple
    try:
        cur_here.execute("""SELECT channel FROM images
                    WHERE img_id = %s """, (img_id, ))
        conn_here.commit()
        results = cur_here.fetchall()
        return results[0][0]
    except:
        print('Not in database')

def get_img_time_gui(img_id, conn_here, cur_here):           # img_here = choose_img = tuple
    try:
        cur_here.execute("""SELECT timepoint FROM images
                    WHERE img_id = %s """, (img_id, ))
        conn_here.commit()
        results = cur_here.fetchall()
        timepoint = (results[0][0] + 1)
        timepoint = int(timepoint)
        return timepoint
    except:
        print('Not in database')

def czi_frametime_gui(czi_name, conn_here, cur_here):
    try:
        cur_here.execute("SELECT frametime FROM czis WHERE czi_name=%s", (czi_name, ))
        conn_here.commit()
        result = cur_here.fetchall()
        return result[0][0]
    except:
        print('Not in database')

def get_tile_id_gui(tile_name, img_id, channel, conn_here, cur_here):
    try:
        query = """
            SELECT t.tile_id                      
            FROM tiles t
            JOIN images i ON i.img_id = t.img_id
            WHERE t.tile_name = %s AND t.img_id = %s AND i.channel = %s;
        """
        cur_here.execute(query, (tile_name, img_id, channel))
        conn_here.commit()
        tile_id = cur_here.fetchall()
        return tile_id[0][0]
    except:
        print('Not in database')

def get_tiles_from_image_gui(img_id, conn_here, cur_here):          # works, gives names in list
    try:
        query = """
            SELECT t.tile_name                      
            FROM tiles t
            JOIN images i ON t.img_id = i.img_id
            WHERE i.img_id = %s;
        """
        cur_here.execute(query, (img_id,))
        conn_here.commit()
        rows = cur_here.fetchall()
        
        # Return just the filenames as a list
        return [row[0] for row in rows]
    except:
        print('Not in database')

def coords_from_image_gui(img_id, conn_here, cur_here):
    try:
        query = """
            SELECT p.xp, p.yp
            FROM points p
            JOIN images i ON p.img_id = i.img_id
            WHERE i.img_id = %s;
        """
        cur_here.execute(query, (img_id,))
        rows = list(cur_here.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        rows_once = list(dict.fromkeys(rows))
        conn_here.commit()
        return rows_once
    except:
        print('Not in database')

def points_in_img_gui(img_id, conn_here, cur_here):
    try:
        query = """
            SELECT xp, yp
            FROM points
            WHERE img_id = %s;
        """
        cur_here.execute(query, (img_id,))
        rows = list(cur_here.fetchall())         # list of tupels
        rows.sort()                     # sorts by x
        conn_here.commit()
        return rows
    except:
        print('Not in database')

def type_of_point_gui(coord, img_id, conn_here, cur_here):
    try:
        query = """
            SELECT point_type
            FROM points 
            WHERE xp = %s AND yp = %s AND img_id = %s;
        """
        cur_here.execute(query, (int(coord[0]), int(coord[1]), int(img_id)))
        result = cur_here.fetchall()[0][0]
        conn_here.commit()
        return result
    except:
        print('Not in database')

def series_from_czi_gui(czi_name, conn_here, cur_here):
    try:
        query = """
            SELECT series
            FROM timeseries
            WHERE czi_name = %s;
        """
        cur_here.execute(query, (czi_name, ))
        rows = list(cur_here.fetchall())     
        rows.sort()                     
        clean_rows = []
        for l in rows:
            int_row = ast.literal_eval(l[0])
            clean_rows.append(int_row)     
        conn_here.commit()
        return clean_rows
    except:
        print('Not in database')

def series_from_img_gui(img_id, conn_here, cur_here):
    try:
        query = """
            SELECT series
            FROM timeseries
            WHERE img_id = %s;
        """
        cur_here.execute(query, (img_id, ))
        rows = list(cur_here.fetchall())      
        rows.sort()  
        clean_rows = []
        for l in rows:
            int_row = ast.literal_eval(l[0])
            clean_rows.append(int_row)                   
        conn_here.commit()
        return clean_rows
    except:
        print('Not in database')

def series_from_here_gui(coord, img_id, conn_here, cur_here):
    try:
        query = """
            SELECT s.series
            FROM timeseries s
            JOIN images i ON s.img_id = i.img_id
            WHERE s.xp = %s AND s.yp = %s AND s.img_id = %s;
        """
        cur_here.execute(query, (int(coord[0]), int(coord[1]), int(img_id)))
        row = list(cur_here.fetchall())      
        row.sort()  
        clean_row = []
        for l in row:
            clean_row = ast.literal_eval(l[0])                 
        conn_here.commit()
        return clean_row
    except:
        print('Not in database')








