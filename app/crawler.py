import requests
from bs4 import BeautifulSoup
import urllib.parse
import logging

# 设置日志记录
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BaiduNewsCrawler:
    """百度新闻数据抓取模块"""
    
    def __init__(self):
        # 基础URL模板
        self.base_url = "https://www.baidu.com/s?rtt=1&bsst=1&cl=2&tn=news&rsv_dl=ns_pc&word={}"
        
        # 请求头信息，模拟浏览器访问
        # 不接受压缩编码，避免解码问题
        self.headers = {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "accept-encoding": "identity",  # 不接受压缩
            "accept-language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
            "cache-control": "max-age=0",
            "connection": "keep-alive",
            "host": "www.baidu.com",
            "sec-ch-ua": '"Chromium";v="142", "Microsoft Edge";v="142", "Not_A Brand";v="99"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "sec-fetch-dest": "document",
            "sec-fetch-mode": "navigate",
            "sec-fetch-site": "none",
            "sec-fetch-user": "?1",
            "upgrade-insecure-requests": "1",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36 Edg/142.0.0.0"
        }
    
    def fetch_news(self, keyword):
        """
        根据关键字抓取百度新闻数据
        
        参数:
            keyword (str): 搜索关键字
            
        返回:
            list: 新闻数据列表，每个元素包含标题、概要、封面、原始URL和来源
        """
        try:
            # 对关键字进行URL编码
            encoded_keyword = urllib.parse.quote(keyword)
            url = self.base_url.format(encoded_keyword)
            
            logger.info(f"开始抓取百度新闻，关键字: {keyword}")
            logger.info(f"请求URL: {url}")
            
            # 发送HTTP请求
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()  # 如果请求失败，抛出异常
            
            logger.info(f"请求成功，状态码: {response.status_code}")
            
            # 解析HTML响应
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 提取新闻数据
            news_list = self._parse_news(soup)
            
            logger.info(f"抓取完成，共获取 {len(news_list)} 条新闻")
            
            return news_list
            
        except Exception as e:
            logger.error(f"抓取百度新闻时出错: {str(e)}")
            return []
    
    def _parse_news(self, soup):
        """
        解析百度新闻HTML页面，提取所需数据
        
        参数:
            soup (BeautifulSoup): HTML解析对象
            
        返回:
            list: 新闻数据列表
        """
        news_list = []
        
        # 尝试多种可能的新闻容器选择器
        # 1. 首先尝试查找所有可能的新闻容器
        potential_containers = []
        
        # 尝试class包含'result'的div
        potential_containers.extend(soup.find_all('div', class_=lambda x: x and 'result' in x))
        
        # 尝试id包含'content_left'的容器内的所有div
        content_left = soup.find('div', id='content_left')
        if content_left:
            potential_containers.extend(content_left.find_all('div'))
        
        # 去重
        potential_containers = list(set(potential_containers))
        
        # logger.info(f"找到 {len(potential_containers)} 个潜在的新闻容器")
        
        for container in potential_containers:
            try:
                # 查找包含新闻链接的a标签
                a_tags = container.find_all('a')
                if not a_tags:
                    continue
                
                # 寻找合适的标题链接（通常包含目标URL）
                for a_tag in a_tags:
                    href = a_tag.get('href', '')
                    # 跳过百度内部链接和空链接
                    if not href or href.startswith('javascript:') or 'baidu.com' in href:
                        continue
                    
                    title = a_tag.get_text(strip=True)
                    if not title:
                        continue
                    
                    # 提取来源
                    source = ''
                    # 尝试查找时间/来源信息
                    time_spans = container.find_all('span')
                    for span in time_spans:
                        span_text = span.get_text(strip=True)
                        if span_text and len(span_text) < 50:  # 来源通常不会太长
                            source = span_text
                            break
                    
                    # 提取概要
                    summary = ''
                    # 尝试查找div或p标签作为概要
                    text_elements = container.find_all(['div', 'p'])
                    for elem in text_elements:
                        elem_text = elem.get_text(strip=True)
                        if elem_text and len(elem_text) > 50 and len(elem_text) < 500:  # 概要长度适中
                            summary = elem_text
                            break
                    
                    # 提取封面图片
                    cover = ''
                    img_tag = container.find('img')
                    if img_tag:
                        cover = img_tag.get('src', '')
                    
                    # 如果有标题和URL，就添加到结果
                    if title and href:
                        news_item = {
                            "title": title,
                            "summary": summary,
                            "cover": cover,
                            "original_url": href,
                            "source": source
                        }
                        news_list.append(news_item)
                        break  # 每个容器只提取一个新闻
                        
            except Exception as e:
                logger.error(f"解析单条新闻时出错: {str(e)}")
                continue
        
        # 去重（根据标题）
        unique_news = []
        seen_titles = set()
        for news in news_list:
            if news['title'] not in seen_titles:
                seen_titles.add(news['title'])
                unique_news.append(news)
        
        return unique_news

# 模块测试
if __name__ == "__main__":
    crawler = BaiduNewsCrawler()
    keyword = "成都"
    news = crawler.fetch_news(keyword)
    
    print(f"共抓取到 {len(news)} 条关于'{keyword}'的新闻")
    for i, item in enumerate(news, 1):
        print(f"\n第{i}条新闻:")
        print(f"标题: {item['title']}")
        print(f"来源: {item['source']}")
        print(f"概要: {item['summary']}")
        print(f"封面: {item['cover']}")
        print(f"原始URL: {item['original_url']}")
