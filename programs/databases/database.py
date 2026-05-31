import sqlite3

conn = sqlite3.connect('czi_imgs_tiles.db')
cur = conn.cursor()



def drop_table(table_name):
    cur.execute(f'DROP TABLE "{table_name}"')
    conn.commit()



def new_czi(czi_name):     
    cur.execute('''
    CREATE TABLE IF NOT EXISTS czis (
    	czi_id INTEGER PRIMARY KEY,
    	czi_name TEXT UNIQUE
    )
    ''')
    conn.commit()                                     # for czis
    cur.execute("INSERT INTO czis (czi_name) VALUES (?)", (str(czi_name),))  # mby need if not in ...
    conn.commit()
    return cur.lastrowid

def set_czi_name(czi_id, name):
    cur.execute("UPDATE czis SET czi_name=? WHERE czi_id=?", (name, czi_id))
    conn.commit()

def look_czis_list():
    cur.execute("SELECT * FROM czis")
    result = cur.fetchall()
    print('id, name')
    for row in result:
        print(row)
    conn.commit()

def choose_czi():

    cur.execute("SELECT czi_name FROM czis")        # benötigt vorher bereits ein new_czi
    conn.commit()
    result = cur.fetchall()
    
    for (i, row) in enumerate(result, start=1):
        print(i, row[0])
    
    n = int(input('Which czi-file? '))
    
    return(result[n-1][0])          # returns name in str

def get_czis_id(czi_name):      # czi_name is from choose_czi
    cur.execute("SELECT czi_id FROM czis WHERE czi_name=?", (czi_name, ))
    conn.commit()
    result = cur.fetchall()
    return int(result[0][0])
    

#%% for images


def new_img(img_name, channel, czi_name):
    czi_name = str(czi_name)
    img_name = str(img_name)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS images (
        img_id INTEGER PRIMARY KEY,
        img_name TEXT,
        czi_id INTEGER,
        czi_name TEXT,
        channel INTEGER,
        UNIQUE (img_name, channel, czi_name),
        FOREIGN KEY (czi_id) REFERENCES czi(czi_id)
    )
    """)
    conn.commit()
    cur.execute("INSERT INTO images (img_name, channel, czi_name) VALUES (?, ?, ?)", (str(img_name), int(channel), str(czi_name)))
    conn.commit()
    return cur.lastrowid

def set_img_name(img_id, name):
    cur.execute("UPDATE images SET img_name=? WHERE img_id=?", (name, img_id))
    conn.commit()

def set_img_channel(img_id, channel):
    cur.execute("UPDATE images SET channel=? WHERE img_id=?", (channel, img_id))
    conn.commit()

def set_img_czi(img_id, czi_id):                     # tile part of image
    cur.execute("UPDATE images SET czi_id=? WHERE img_id=?", (czi_id, img_id))
    conn.commit()

def set_img_czi_name(img_id, czi_name):                     # tile part of image
    cur.execute("UPDATE images SET czi_name=? WHERE img_id=?", (czi_name, img_id))
    conn.commit()

def look_imgs_list():
    cur.execute("SELECT * FROM images")
    result = cur.fetchall()
    print('id, name, czi_id, czi_name, channel')
    for row in result:
        print(row)
    conn.commit()


# to take specific imgs for rgb and so
# SELECT FROM WHERE UNIQUE
# https://www.sqlitetutorial.net/sqlite-where/

def choose_img():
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

def choose_img_id():
    czi_here = choose_czi()
    channel = int(input('Which channel? '))
    cur.execute("""SELECT img_name FROM images
                WHERE czi_name=? AND
                channel=? """,
                (czi_here, channel))
    conn.commit()
    result = cur.fetchall()
	
    print('number   czi   channel   image') 
    for (i, row) in enumerate(result, start=1):
        print(i, czi_here, channel, row[0])
    n = int(input('Which image file? '))
    return(n)


def take_img(img_here):             # img_here = choose_img = tuple
    czi_name = img_here[0]
    channel = img_here[1]
    img_name = img_here[2]
    cur.execute("""SELECT * FROM images
                WHERE czi_name=? AND
                channel=? AND
                img_name=? """,
                (czi_name, channel, img_name))
    results = cur.fetchall()
    return results
    conn.commit()
    # return 



def get_img_id(img_here):           # img_here = choose_img = tuple
    czi_name = img_here[0]
    channel = img_here[1]
    img_name = img_here[2]
    cur.execute("""SELECT img_id FROM images
                WHERE czi_name=? AND
                channel=? AND
                img_name=? """,
                (czi_name, channel, img_name))
    results = cur.fetchall()
    return results[0][0]
    conn.commit()



#%% for tiles


def new_tile(tile_name, x0, y0, img_id): 
    cur.execute("""
    CREATE TABLE IF NOT EXISTS tiles (
        tile_id INTEGER PRIMARY KEY,
        x0 INTEGER,
        y0 INTEGER,
        tile_name TEXT,
        img_id INTEGER,
        UNIQUE (tile_name, img_id)
        FOREIGN KEY (img_id) REFERENCES images(img_id)
    )
    """)
    conn.commit()                  
    cur.execute("INSERT INTO tiles (tile_name, x0, y0, img_id) VALUES (?, ?, ?,?)", (str(tile_name), x0, y0, str(img_id)))
    conn.commit()
    return cur.lastrowid

def set_x_tile(tile_id, x0):          # maybe add to create new
    cur.execute("UPDATE tiles SET x0=? WHERE tile_id=?", (x0, tile_id))
    conn.commit()

def set_y_tile(tile_id, y0):          # maybe add to create new
    cur.execute("UPDATE tiles SET y0=? WHERE tile_id=?", (y0, tile_id))
    conn.commit()

def set_tilename(tile_id, name):
    cur.execute("UPDATE tiles SET tile_name=? WHERE tile_id=?", (name, tile_id))
    conn.commit()

def set_tile_img(tile_id, img_id):                     # tile part of image
    cur.execute("UPDATE tiles SET img_id=? WHERE tile_id=?", (img_id, tile_id))
    conn.commit()

def look_tiles_list():
    cur.execute("SELECT * FROM tiles")
    result = cur.fetchall()
    print('id, x0, y0, name, img')
    for row in result:
        print(row)
    conn.commit()

# functions

# gives all tiles of image in list
def get_tiles_from_image(img_id):          # works, gives names in list
    query = """
        SELECT t.tile_name                      
        FROM tiles t
        JOIN images i ON t.img_id = i.img_id
        WHERE i.img_id = ?;
    """
    cur.execute(query, (img_id,))
    rows = cur.fetchall()
    
    # Return just the filenames as a list
    return [row[0] for row in rows]
    conn.commit()

# coords from tile from spec image
def get_coords_from_image_tile(tile_name, img_id):          # gives x0, y0
    query = """
        SELECT t.x0, t.y0
        FROM tiles t
        JOIN images i ON i.img_id = t.img_id
        WHERE t.tile_name = ? AND i.img_id = ?;
    """
    cur.execute(query, (tile_name, img_id))
    xy = cur.fetchall()
    
    return xy#[0]
    conn.commit()

# combined functions
# all tile coords of img
def get_coords_from_image(img_id):
    img_tile_list = get_tiles_from_image(img_id)       # needs img_id
    tile_coords_list = []
    for tile in img_tile_list:
        tile_coords_list.append([tile, get_coords_from_image_tile(tile, img_id)])
    return tile_coords_list
    conn.commit()

#%% for points

# 18.03.2026

# parameters: point_id, img, y, x, type

# id
# img : set_point_image(point_id, img_id)
# y,x : 
# type : mitosis/apopnoe
# 

def new_point(img_id, coords):          # tupel from get_coords()
    xp = coords[0]
    yp = coords[1]
    cur.execute("""
    CREATE TABLE IF NOT EXISTS points (
        point_id INTEGER PRIMARY KEY,
        point_type TEXT,
        xp INTEGER,
        yp INTEGER,
        img_id INTEGER,
        UNIQUE (point_id, img_id)
        FOREIGN KEY (img_id) REFERENCES images(img_id)
    )
    """)
    conn.commit()                  
    cur.execute("INSERT INTO points (xp, yp, img_id) VALUES (?, ?, ?)", (xp, yp, img_id))
    conn.commit()
    return cur.lastrowid

def set_x_point(point_id, xp):          # maybe add to create new
    cur.execute("UPDATE points SET xp=? WHERE point_id=?", (xp, point_id))
    conn.commit()

def set_y_point(point_id, yp):          # maybe add to create new
    cur.execute("UPDATE points SET yp=? WHERE point_id=?", (yp, point_id))
    conn.commit()

def set_type_point(point_id, point_type):          # maybe add to create new, only mitosis or
    cur.execute("UPDATE points SET point_type=? WHERE point_id=?", (point_type, point_id))
    conn.commit()

def set_point_img(point_id, img_id):                     # tile part of image
    cur.execute("UPDATE points SET img_id=? WHERE point_id=?", (img_id, point_id))
    conn.commit()


def img_points(img_id):
    query = """
        SELECT p.xp, p.yp
        FROM points p
        JOIN images i ON p.img_id = i.img_id
        WHERE i.img_id = ?;
    """
    cur.execute(query, (img_id,))
    rows = list(cur.fetchall())         # list of tupels
    
    return rows
    conn.commit()
    
def look_img_points(img_id):
    print(img_points(img_id))

def look_points_list():
    cur.execute("SELECT * FROM points")
    result = cur.fetchall()
    for row in result:
        print(row)
    conn.commit()

# get type from coords

# number from img

# maybe in 05_coords
