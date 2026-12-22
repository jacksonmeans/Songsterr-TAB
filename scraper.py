from selenium import webdriver
import time
from selenium.webdriver.common.by import By
import io
from io import BytesIO
from selenium.webdriver.common.keys import Keys
#import urllib.parse
from PIL import Image
import json
import os

driver = webdriver.Edge()

driver.get('https://www.songsterr.com')

for _ in range(9):
    driver.execute_script("document.getElementById('search-wrap').scrollTop += 20000")

    time.sleep(2)

songs_artists = driver.find_elements(By.XPATH, '//*[@id="search-wrap"]/div/div[2]/a/div[1]')

songs_artists = [title.text for title in songs_artists]
print(songs_artists)

with open("songs_artists.txt", "w", encoding="utf-8") as f:
    for i in songs_artists:
        f.write(i)
        f.write('\n')
        
driver.quit()



os.mkdir(os.getcwd() + '/album_covers')
os.mkdir(os.getcwd() + '/tab')

tab_info_test = []
with open("songs_artists.txt", "r", encoding="utf-8") as f:
    for i in range(500):
        driver = webdriver.Edge()
        #can use urllib.parse.quote() instead, or keep song and artist as readline and in the driver.get() use song.translate() or urllib.parse.quote(song)
        song = f.readline()[:-1].translate(str.maketrans({'&': '%26', '?': '', "'": '%27', ',': '%2C'}))
        artist = f.readline()[:-1].translate(str.maketrans({'&': '%26', '?': '', "'": '%27', ',': '%2C'}))
        driver.get('https://www.songsterr.com/?pattern=' + song + ' ' + artist)

        #weird behavior with black dog, appears to be another ui element over it on browser, and in driver appears to scroll before clicking it
        try:
            driver.find_element(By.XPATH, '//*[@id="search-wrap"]/div/div[2]/a[1]').click()
        except:
            driver.find_element(By.ID, 'search-wrap').send_keys(Keys.UP)
            driver.find_element(By.XPATH, '//*[@id="search-wrap"]/div/div[2]/a[1]').click()
        
        try:
            #not working
            driver.find_element(By.XPATH, '//*[@id="app"]/div[1]/div/div[2]/button').click()
        except:
            pass
        time.sleep(2)

        guitar_info = driver.find_element(By.XPATH, '//*[@id="header"]/div/div[1]')
        guitar_tone = guitar_info.text.split('\n')[0]
        try:
            guitarist = guitar_info.text.split('\n')[1].split(' | ')[0]
            guitar = guitar_info.text.split('\n')[1].split(' | ')[1]
            lead_rhythm = guitar_info.text.split('\n')[1].split(' | ')[2]
        except IndexError:
            try:
                guitarist = guitar_info.text.split('\n')[1].split(' | ')[0]
            except IndexError:
                try:
                    guitar = guitar_info.text.split('\n')[1].split(' | ')[0]
                    lead_rhythm = guitar_info.text.split('\n')[1].split(' | ')[1]
                except IndexError:
                    try:
                        guitar = guitar_info.text.split('\n')[1].split(' | ')[0]
                    except IndexError:
                        try:
                            lead_rhythm = guitar_info.text.split('\n')[1].split(' | ')[0]
                        except IndexError:
                            pass
            else:
                try:
                    guitar = guitar_info.text.split('\n')[1].split(' | ')[1]
                except IndexError:
                    try:
                        lead_rhythm = guitar_info.text.split('\n')[1].split(' | ')[1]
                    except IndexError:
                        pass
        tab = driver.find_element(By.XPATH, '//*[@id="tablature"]/div[1]').screenshot_as_png
        imageStream = io.BytesIO(tab)
        image = Image.open(imageStream)
        image.save(f'{os.getcwd()}/tab/{i}.png')

        driver.find_element(By.XPATH, '//*[@id="control-play"]').click()
        time.sleep(.15)
        album_cover = driver.find_element(By.XPATH, '//*[@id="youtube-container"]').screenshot_as_png
        driver.quit()
        imageStream = io.BytesIO(album_cover)
        image = Image.open(imageStream)
        image.save(f'{os.getcwd()}/album_covers/{i}.png')

        tab_info_test.append({'Song': song, 'Artist': artist, 'Guitarist': guitarist, 'Guitar': guitar, 'Lead/Rhythm': lead_rhythm, 'Guitar Tone': guitar_tone})
        driver.quit()

for i in tab_info_test:
    i['Song'] = i['Song'].replace('%26', '&').replace('%27', "'").replace('%2C', ',')
    i['Artist'] = i['Artist'].replace('%26', '&').replace('%27', "'").replace('%2C', ',')
json.dump(tab_info_test, open("tab_info.json", 'w'))
#manually changed https://www.songsterr.com/a/wsa/linkin-park-numb-fingerstyle-tab-s91316