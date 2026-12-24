/// One day's scoring inputs. A nil group means an input was missing, so that activity gets no score for the day.
public struct DayWeather: Equatable, Sendable {
    public let day: CalendarDay
    public let outdoor: OutdoorInputs?
    public let surf: SurfInputs?
    public let ski: SkiInputs?

    public init(day: CalendarDay, outdoor: OutdoorInputs?, surf: SurfInputs?, ski: SkiInputs?) {
        self.day = day
        self.outdoor = outdoor
        self.surf = surf
        self.ski = ski
    }
}

/// Wind and gusts are maxima, and rain a total, over 08:00-18:00 local time.
public struct OutdoorInputs: Equatable, Sendable {
    public var rain: Double
    public var maxTemperature: Double
    /// Sunshine as a share of daylight, 0-1.
    public var sunShare: Double
    public var wind: Double
    public var gust: Double
    public var stormy: Bool

    public init(rain: Double, maxTemperature: Double, sunShare: Double, wind: Double, gust: Double, stormy: Bool) {
        self.rain = rain
        self.maxTemperature = maxTemperature
        self.sunShare = sunShare
        self.wind = wind
        self.gust = gust
        self.stormy = stormy
    }
}

/// Wave height and period are means over 08:00-18:00 local time.
public struct SurfInputs: Equatable, Sendable {
    public var waveHeight: Double
    public var wavePeriod: Double
    public var wind: Double
    /// Where the wind comes from at the windiest hour, in degrees. Shown, never scored.
    public var windDirection: Double?
    public var stormy: Bool

    public init(waveHeight: Double, wavePeriod: Double, wind: Double, windDirection: Double?, stormy: Bool) {
        self.waveHeight = waveHeight
        self.wavePeriod = wavePeriod
        self.wind = wind
        self.windDirection = windDirection
        self.stormy = stormy
    }
}

/// Weather at the ski area's top height, with temperature adjusted to mid-mountain.
public struct SkiInputs: Equatable, Sendable {
    /// Metres; the deeper of town and ski area.
    public var snowDepth: Double
    public var maxTemperature: Double
    /// Centimetres.
    public var freshSnow: Double
    public var wind: Double
    public var gust: Double
    public var sunshineHours: Double

    public init(snowDepth: Double, maxTemperature: Double, freshSnow: Double, wind: Double, gust: Double, sunshineHours: Double) {
        self.snowDepth = snowDepth
        self.maxTemperature = maxTemperature
        self.freshSnow = freshSnow
        self.wind = wind
        self.gust = gust
        self.sunshineHours = sunshineHours
    }
}
