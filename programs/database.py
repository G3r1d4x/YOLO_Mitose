import sqlite3

conn = sqlite3.connect('czi_imgs_tiles.db')
cur = conn.cursor()

def new_czi(czi_name):                                          # for czis
    cur.execute('''
    CREATE TABLE IF NOT EXISTS czis (
    	czi_id INTEGER PRIMARY KEY,
    	czi_name TEXT UNIQUE
    )
    ''')
    conn.commit()                                     # for czis
    cur.execute("INSERT INTO czis (czi_name) VALUES (?)", (czi_name,))
    conn.commit()
    return cur.lastrowid

def set_czi_name(czi_id, name):
    cur.execute("UPDATE czis SET czi_name=? WHERE czi_id=?", (name, czi_id))
    conn.commit()

def look_czis():
    cur.execute("SELECT * FROM czis")
    result = cur.fetchall()
    for row in result:
        print(row)

# for images



def new_img(img_name):                                          # for images
    cur.execute("""
    CREATE TABLE IF NOT EXISTS images (
        img_id INTEGER PRIMARY KEY,
        img_name TEXT,
        czi_id INTEGER,
        FOREIGN KEY (czi_id) REFERENCES czi(czi_id)
    )
    """)
    conn.commit()
    cur.execute("INSERT INTO images (img_name) VALUES (?)", (img_name,))
    conn.commit()
    return cur.lastrowid

def set_imgname(img_id, name):
    cur.execute("UPDATE images SET img_name=? WHERE img_id=?", (name, img_id))
    conn.commit()

def set_img_czi(img_id, czi_id):                     # tile part of image
    cur.execute("UPDATE images SET czi_id=? WHERE img_id=?", (czi_id, img_id))
    conn.commit()

def look_imgs():
    cur.execute("SELECT * FROM images")
    result = cur.fetchall()
    for row in result:
        print(row)

# for tiles



def new_tile(tile_name, x0, y0):       
    cur.execute("""
    CREATE TABLE IF NOT EXISTS tiles (
        tile_id INTEGER PRIMARY KEY,
        x0 INTEGER,
        y0 INTEGER,
        tile_name TEXT,
        img_id INTEGER,
        FOREIGN KEY (img_id) REFERENCES images(img_id)
    )
    """)
    conn.commit()            
    cur.execute("INSERT INTO tiles (tile_name, x0, y0) VALUES (?)", (tile_name, x0, y0))
    conn.commit()
    return cur.lastrowid

def set_x(tile_id, x0):          # maybe add to create new
    cur.execute("UPDATE tiles SET x0=? WHERE tile_id=?", (x0, tile_id))
    conn.commit()

def set_y(tile_id, y0):          # maybe add to create new
    cur.execute("UPDATE tiles SET y0=? WHERE tile_id=?", (y0, tile_id))
    conn.commit()

def set_tilename(tile_id, name):
    cur.execute("UPDATE tiles SET tile_name=? WHERE tile_id=?", (name, tile_id))
    conn.commit()

def set_tile_img(tile_id, img_id):                     # tile part of image
    cur.execute("UPDATE tiles SET img_id=? WHERE tile_id=?", (img_id, tile_id))
    conn.commit()

def look_tiles():
    cur.execute("SELECT * FROM tiles")
    result = cur.fetchall()
    for row in result:
        print(row)

# functions

# gives all tiles of image in list
def get_tiles_from_image(image_name):          # works, gives names in list
    query = """
        SELECT t.tile_name                      
        FROM tiles t
        JOIN images i ON t.img_id = i.img_id
        WHERE i.img_name = ?;
    """
    cur.execute(query, (image_name,))
    rows = cur.fetchall()
    
    # Return just the filenames as a list
    return [row[0] for row in rows]


# coords from tile from spec image
def get_coords_from_image_tile(tile_name, image_name):          # soll x0, y0
    query = """
        SELECT t.x0, t.y0
        FROM tiles t
        JOIN images i ON i.img_id = t.img_id
        WHERE t.filename = ? AND i.img_name = ?;
    """
    cur.execute(query, (tile_name, image_name))
    xy = cur.fetchall()
    
    return xy

# combined functions
def get_coords_from_name(image_name):
    img_tile_list = get_tiles_from_image(str(image_name))
    tile_coords_list = []
    for tile in img_tile_list:
        tile_coords_list.append([tile, get_coords_from_image_tile(tile, image_name)])
    return tile_coords_list
