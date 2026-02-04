/**
 * 全局图片URL处理函数
 * 将相对路径转换为完整的后端URL
 */
export function useImageUrl() {
  const BACKEND_URL = 'http://localhost:8000'

  /**
   * 获取完整的图片URL
   * @param url - 图片URL（可以是相对路径或完整URL）
   * @returns 完整的图片URL
   */
  const getImageUrl = (url) => {
    if (!url) return ''

    // 如果已经是完整URL，直接返回
    if (url.startsWith('http://') || url.startsWith('https://')) {
      return url
    }

    // 拼接后端URL
    return `${BACKEND_URL}${url}`
  }

  return {
    getImageUrl
  }
}
