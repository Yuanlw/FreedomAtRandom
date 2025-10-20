const app = getApp()

describe('Index Page', () => {
  let page
  const mockLocation = {
    latitude: 39.9042,
    longitude: 116.4074
  }
  const mockWeather = {
    temperature: 20,
    weather: '晴',
    humidity: 50
  }

  beforeEach(() => {
    page = {
      data: {
        location: null,
        weather: null,
        address: '',
        isLocationLoading: false,
        isWeatherLoading: false
      },
      setData: jest.fn(),
      getLocation: jest.fn(),
      getLocationInfo: jest.fn(),
      getWeatherInfo: jest.fn(),
      selectMode: jest.fn()
    }
  })

  describe('getLocation', () => {
    it('should set location and call getLocationInfo and getWeatherInfo on success', () => {
      wx.getLocation = jest.fn().mockImplementation(({ success }) => {
        success(mockLocation)
      })

      page.getLocation()
      expect(page.setData).toHaveBeenCalledWith({
        location: mockLocation,
        isLocationLoading: false
      })
      expect(page.getLocationInfo).toHaveBeenCalledWith(mockLocation)
      expect(page.getWeatherInfo).toHaveBeenCalledWith(mockLocation)
    })

    it('should retry on failure and use default location after max retries', () => {
      const maxRetries = 3
      let retryCount = 0
      
      wx.getLocation = jest.fn().mockImplementation(({ fail }) => {
        retryCount++
        if (retryCount < maxRetries) {
          fail({ errMsg: 'getLocation:fail' })
        } else {
          fail({ errMsg: 'getLocation:fail max retries' })
        }
      })

      page.getLocation()
      expect(retryCount).toBe(maxRetries)
      expect(page.setData).toHaveBeenCalledWith({
        location: {
          latitude: 39.9042,
          longitude: 116.4074
        },
        isLocationLoading: false
      })
    })
  })

  describe('getLocationInfo', () => {
    it('should update location with address on success', () => {
      const mockAddress = '北京市朝阳区'
      wx.request = jest.fn().mockImplementation(({ success }) => {
        success({
          data: {
            result: {
              formatted_address: mockAddress
            }
          }
        })
      })

      page.getLocationInfo(mockLocation)
      expect(page.setData).toHaveBeenCalledWith({
        address: mockAddress
      })
    })

    it('should set default address on failure', () => {
      wx.request = jest.fn().mockImplementation(({ fail }) => {
        fail({ errMsg: 'request:fail' })
      })

      page.getLocationInfo(mockLocation)
      expect(page.setData).toHaveBeenCalledWith({
        address: '未知位置'
      })
    })
  })

  describe('getWeatherInfo', () => {
    it('should update weather data on success', () => {
      wx.request = jest.fn().mockImplementation(({ success }) => {
        success({
          data: mockWeather
        })
      })

      page.getWeatherInfo(mockLocation)
      expect(page.setData).toHaveBeenCalledWith({
        weather: mockWeather,
        isWeatherLoading: false
      })
    })

    it('should use default weather data on failure', () => {
      wx.request = jest.fn().mockImplementation(({ fail }) => {
        fail({ errMsg: 'request:fail' })
      })

      page.getWeatherInfo(mockLocation)
      expect(page.setData).toHaveBeenCalledWith({
        weather: {
          temperature: 20,
          weather: '晴',
          humidity: 50
        },
        isWeatherLoading: false
      })
    })
  })

  describe('selectMode', () => {
    it('should show toast when location is not available', () => {
      page.data.location = null
      wx.showToast = jest.fn()

      page.selectMode('random')
      expect(wx.showToast).toHaveBeenCalledWith({
        title: '请先获取位置信息',
        icon: 'none'
      })
    })

    it('should navigate to random mode page', () => {
      page.data.location = mockLocation
      wx.navigateTo = jest.fn()

      page.selectMode('random')
      expect(wx.navigateTo).toHaveBeenCalledWith({
        url: '/pages/random/random'
      })
    })

    it('should navigate to smart mode page', () => {
      page.data.location = mockLocation
      wx.navigateTo = jest.fn()

      page.selectMode('smart')
      expect(wx.navigateTo).toHaveBeenCalledWith({
        url: '/pages/smart/smart'
      })
    })
  })
}) 