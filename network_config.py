"""
network_config.py

高级网络配置与代理管理器
此模块负责管理和提供适用于当前环境的代理配置。
它允许用户通过配置文件或代码动态设置代理，以适配不同的网络环境（如无代理、Clash、公司代理等）。
"""

import os
import platform


class ProxyManager:
    """
    代理管理器类
    负责根据配置生成 requests 库可用的 proxies 字典。
    """

    def __init__(self):
        self._config = self._load_config_from_env()

    def _load_config_from_env(self):
        """
        从环境变量或默认设置加载代理配置。
        这里可以根据需要扩展为从 config.ini 或 JSON 文件加载。
        """
        # 默认配置：不使用代理
        config = {
            'use_proxy': False,
            'http_proxy': '',
            'https_proxy': ''
        }

        # 你可以通过设置环境变量来快速切换
        # 例如: set USE_PROXY=true & set HTTP_PROXY_ADDR=http://127.0.0.1:7890
        use_proxy_env = os.environ.get('USE_PROXY', '').lower() == 'true'
        http_proxy_env = os.environ.get('HTTP_PROXY_ADDR', '')
        https_proxy_env = os.environ.get('HTTPS_PROXY_ADDR', '')

        if use_proxy_env and http_proxy_env and https_proxy_env:
            config['use_proxy'] = True
            config['http_proxy'] = http_proxy_env
            config['https_proxy'] = https_proxy_env
            print(f"[ProxyManager] 从环境变量加载代理配置: {http_proxy_env}")

        return config

    def get_requests_proxies(self):
        """
        获取适用于 requests 库的 proxies 参数字典。
        Returns:
            dict or None: 如果 use_proxy 为 True，则返回 proxies 字典；否则返回 None。
        """
        if self._config['use_proxy']:
            return {
                'http': self._config['http_proxy'],
                'https': self._config['https_proxy']
            }
        else:
            return None

    def set_proxy(self, http_addr, https_addr):
        """
        动态设置代理（例如在代码中为 Clash 配置）。
        Args:
            http_addr (str): HTTP代理地址
            https_addr (str): HTTPS代理地址
        """
        self._config['use_proxy'] = True
        self._config['http_proxy'] = http_addr
        self._config['https_proxy'] = https_addr
        print(f"[ProxyManager] 已动态设置代理: {http_addr}")


# --- 全局实例 ---
# 创建一个全局的管理器实例，供整个项目使用
proxy_manager = ProxyManager()


def get_proxies():
    """
    便捷函数：获取当前的代理配置。
    这是推荐给其他模块（如 downloader, tag_writer）调用的函数。
    """
    return proxy_manager.get_requests_proxies()


def setup_clash_proxy():
    """
    便捷函数：为 Clash 用户快速设置默认代理。
    由于使用 TUN 模式，我们不设置任何代理，让系统直接处理。
    """
    print("[ProxyManager] 已检测到 TUN 模式，将不设置代理。")
    # 不做任何操作，保持默认设置（无代理）


def setup_no_proxy():
    """
    便捷函数：显式设置为不使用代理。
    """
    proxy_manager._config['use_proxy'] = False


if __name__ == "__main__":
    print("=" * 50)
    print("🚀 ProxyManager 调试模式")
    print(f"当前操作系统: {platform.system()}")
    print("-" * 50)
    
    # 示例：为 Clash 用户设置
    setup_clash_proxy()
    print(f"当前代理配置: {get_proxies()}")
    
    # 示例：切换为不使用代理
    setup_no_proxy()
    print(f"切换后代理配置: {get_proxies()}")
    
    print("=" * 50)