import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import NoSuchElementException, TimeoutException 

# Chromeを動かすためのリモコン（ChromeDriver）の場所
CHROME_DRIVER_PATH = 'C:/Users/e2023145/OneDrive - 尾道市立大学/デスクトップ/ゼミ/chromedriver-win64/chromedriver.exe' 
# データを取りたい食べログのURL
TARGET_URL = 'https://tabelog.com/hiroshima/A3406/A340302/34017438/dtlrvwlst/?pal=hiroshima&rcd=34017438&srt=&sby=&smp=1&use_type=0&rvw_part=all&lc=1' 
# 保存するCSVファイル名
SAVE_FILE = 'reviews_simplest_code.csv'

# 関数定義 --------------------------------------------------------------------------------

def collect_reviews(url, driver_path): # 関数名
    review_data_list = [] # 集めたデータをこのリストに入れる
    service = Service(executable_path=driver_path)
    options = webdriver.ChromeOptions()
    options.add_argument('--incognito') # シークレットモードで起動！ネットを参照

    driver = None 
    try:
        print("ブラウザを起動")
        driver = webdriver.Chrome(service=service, options=options)
        driver.set_page_load_timeout(60) 
        driver.get(url)
        print(f"URLにアクセス")
        time.sleep(5) # ページが完全に開くのを待つ

        #「もっと見る」ボタン連打処理
        print("「もっと見る」ボタンをおす")
                
        while True:
            try:
                # ボタンを探す
                show_button = driver.find_element(
                    By.CSS_SELECTOR, 
                    '.rvw-showall-trigger__target'
                )
                
                # ボタンがあればクリック！
                show_button.click()
                print(" -> クリック成功！")
                time.sleep(3) # 展開されるのを待つ
                
                # スクロールして次のボタンを探しやすくする
                driver.execute_script("window.scrollBy(0, 500);") 
                time.sleep(1) 

            except NoSuchElementException:
                # ボタンが見つからなくなったら、ループを終わる
                print("ボタン以上")
                break 
            
            except Exception as e:
                # その他のエラーなら、処理を一旦止めて次に進む
                print(f"クリック中にエラー: {e}")
                break
        
        # 口コミ本文の取得
        print("口コミ本文取得")
        
        # 全口コミの塊を探す（これが見つからないとデータは取れない）
        review_elements = driver.find_elements(By.CLASS_NAME, 'js-rvw-item-wrapper') 
        print(f"-> 口コミ {len(review_elements)} 件") 
        
        for i, review_el in enumerate(review_elements):
            review_text = 'エラー' # 失敗したことがわかるように初期化
            
            try:
                # 頑張って調べた、本文の場所（セレクタ）を使う
                review_text_element = review_el.find_element(By.CSS_SELECTOR, '.rvw-item__rvw-comment p')
                review_text = review_text_element.text.strip()
                
                # リストに追加！
                review_data_list.append({
                    '本文': review_text,
                    '順番': i + 1
                })

            except NoSuchElementException as e:
                # 本文が見つからなかったら、この口コミは諦めて次へ
                print(f"口コミ #{i+1} は本文が無かったのでスキップ。") 
                continue 

        print(f"✅ データ収集完了！合計 {len(review_data_list)} 件")
        
    except Exception as e:
        # 致命的なエラーはここでキャッチ
        print(f"プログラムが停止: {e}")
    finally:
        # 最後に必ずブラウザを閉じる
        if driver:
            print("ブラウザ終了")
            driver.quit()
            
    return review_data_list

# CSV保存関数 ----------------------------------------------------------------
def save_csv(data, filename):
    # if文：データがあるか確認
    if not data:
        print("保存するデータなし")
        return
    df = pd.DataFrame(data)
    # 日本語が化けないようにutf-8-sigで保存する
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    print(f"データを {filename} に保存！")

# 実行部分 ---------------------------------------------------------------------

if __name__ == '__main__':
    all_reviews = collect_reviews(TARGET_URL, CHROME_DRIVER_PATH)
    save_csv(all_reviews, SAVE_FILE)