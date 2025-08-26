import sys
import io
import os
import aiofiles
import requests
import asyncio
import aiohttp
from fake_useragent import UserAgent
from bs4 import BeautifulSoup

if not os.path.exists('image'):
    os.makedirs('image')

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

storage_num = 1

ua = UserAgent()
link = 'https://zastavok.net'
image_num = 0
semaphore = asyncio.Semaphore(5) 
  

# Создаем директорию для изображений
if not os.path.exists('image'):
    os.makedirs('image')


class AsyncImageParser:
    def __init__(self):
        self.ua = UserAgent()
        self.link = 'https://zastavok.net/'
        self.image_num = 0
        self.semaphore = asyncio.Semaphore(10)  # Ограничиваем количество одновременных запросов
    
    async def parse_site(self):
        async with aiohttp.ClientSession() as session:
            tasks = []
            for storage_num in range(1, 2451):  # от 1 до 2450
                task = asyncio.create_task(self.process_page(session, storage_num))
                tasks.append(task)
                
                # Ограничиваем количество одновременных задач
                if len(tasks) >= 50:
                    await asyncio.gather(*tasks)
                    tasks = []
            
            # Обрабатываем оставшиеся задачи
            if tasks:
                await asyncio.gather(*tasks)
    
    async def process_page(self, session, storage_num):
        # Используем семафор для ограничения одновременных запросов
        async with self.semaphore:
            headers = {'User-Agent': self.ua.random}
            
            try:
                # Загружаем основную страницу
                async with session.get(f'{self.link}{storage_num}', headers=headers) as response:
                    response.raise_for_status()
                    html = await response.text()
                    
                    soup = BeautifulSoup(html, 'lxml')
                    block = soup.find('div', class_='block-photo')
                    
                    if not block:
                        print(f"Блок не найден на странице {storage_num}")
                        return
                    
                    all_images = block.find_all('div', class_='short_full')
                    
                    # Обрабатываем каждое изображение на странице
                    for image in all_images:
                        image_link = image.find('a')
                        if not image_link:
                            continue
                            
                        image_link = image_link.get('href')
                        await self.download_image(session, headers, image_link)
                
                print(f"Обработана страница {storage_num}")
                
            except Exception as e:
                print(f"Ошибка на странице {storage_num}: {str(e)}")
    
    async def download_image(self, session, headers, image_link):
        try:
            # Загружаем страницу с изображением
            async with session.get(f'{self.link}{image_link}', headers=headers) as response:
                response.raise_for_status()
                html = await response.text()
                
                download_soup = BeautifulSoup(html, 'lxml')
                download_block = download_soup.find('div', class_='image_data')
                
                if download_block:
                    download_block = download_block.find('div', class_='block_down')
                    if download_block:
                        result_link = download_block.find('a')
                        if result_link:
                            result_link = result_link.get('href')
                            await self.save_image(session, headers, result_link)
        
        except Exception as e:
            print(f"Ошибка при загрузке изображения {image_link}: {str(e)}")
    
    async def save_image(self, session, headers, result_link):
        try:
            # Загружаем само изображение
            async with session.get(f'{self.link}{result_link}', headers=headers) as response:
                response.raise_for_status()
                
                # Определяем расширение файла
                content_type = response.headers.get('Content-Type', '')
                if 'jpeg' in content_type or 'jpg' in content_type:
                    ext = '.jpg'
                elif 'png' in content_type:
                    ext = '.png'
                elif 'gif' in content_type:
                    ext = '.gif'
                else:
                    ext = '.jpg'  # по умолчанию
                
                # Сохраняем изображение
                async with aiofiles.open(f'image/{self.image_num}{ext}', 'wb') as file:
                    async for chunk in response.content.iter_chunked(1024):
                        await file.write(chunk)
                
                print(f"Скачано изображение {self.image_num}{ext}")
                self.image_num += 1
                
        except Exception as e:
            print(f"Ошибка при сохранении изображения {result_link}: {str(e)}")

async def main():
    parser = AsyncImageParser()
    await parser.parse_site()

if __name__ == '__main__':
    asyncio.run(main())





# for storage in range(2450):
#     try:
#         headers = {'User-Agent': ua.random}
#         response = requests.get(f'{link}{storage_num}', headers=headers)
#         response.raise_for_status()  # Проверяем статус ответа
        
#         soup = BeautifulSoup(response.text, 'lxml')
#         block = soup.find('div', class_='block-photo')
        
#         if not block:
#             print(f"Блок не найден на странице {storage_num}")
#             storage_num += 1
#             continue
            
#         all_images = block.find_all('div', class_='short_full')
        
#         for image in all_images:
#             image_link = image.find('a')
#             if not image_link:
#                 continue
                
#             image_link = image_link.get('href')
#             download_storage = requests.get(f'{link}{image_link}', headers=headers)
#             download_storage.raise_for_status()
            
#             download_soup = BeautifulSoup(download_storage.text, 'lxml')
#             download_block = download_soup.find('div', class_='image_data')
            
#             if download_block:
#                 download_block = download_block.find('div', class_='block_down')
#                 if download_block:
#                     result_link = download_block.find('a')
#                     if result_link:
#                         result_link = result_link.get('href')
#                         image_bytes = requests.get(f'{link}{result_link}', headers=headers)
#                         image_bytes.raise_for_status()
                        
#                         with open(f'image/{image_num}.jpg', 'wb') as file:
#                             file.write(image_bytes.content)
                            
#                         print(f"Скачано изображение {image_num}.jpg")
#                         image_num += 1

#         print(f"Обработана страница {storage_num}")
#         storage_num += 1

#     except Exception as e:
#         print(f"Ошибка на странице {storage_num}: {str(e)}")
#         storage_num += 1
#         continue