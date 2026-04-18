"use client"

import { useEffect, useState } from "react"
import { Header } from "@/components/header"
import { MetricsCard } from "@/components/metrics-card"
import { PipelineStage } from "@/components/pipeline-stage"
import { MetricsChart } from "@/components/metrics-chart"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Button } from "@/components/ui/button"
import { fetchMetrics, fetchHealth, type MetricsResponse } from "@/lib/api"
import { 
  Database, 
  Sparkles, 
  MapPin, 
  Layers, 
  AlertTriangle, 
  RefreshCw,
  Activity
} from "lucide-react"

export default function Home() {
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null)
  const [health, setHealth] = useState<string>("unknown")
  const [loading, setLoading] = useState(true)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)

  const fetchData = async () => {
    try {
      setLoading(true)
      const [metricsData, healthData] = await Promise.all([
        fetchMetrics(),
        fetchHealth()
      ])
      setMetrics(metricsData)
      setHealth(healthData.status)
      setLastUpdated(new Date())
    } catch (error) {
      console.error("Failed to fetch data:", error)
      setHealth("error")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 10000) // Refresh every 10 seconds
    return () => clearInterval(interval)
  }, [])

  const chartData = metrics ? [
    { name: "Raw Records", value: metrics.raw_count },
    { name: "Enriched", value: metrics.enriched_count },
    { name: "Geolocated", value: metrics.geolocated_count },
    { name: "Canonical", value: metrics.canonical_count },
  ] : []

  const calculateProgress = (current: number, target: number) => {
    if (target === 0) return 0
    return Math.min((current / target) * 100, 100)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      <Header />
      
      <main className="container mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-3xl font-bold text-foreground mb-2">Dashboard</h2>
            <p className="text-muted-foreground">
              Real-time monitoring of your ETL pipeline
              {lastUpdated && ` • Last updated: ${lastUpdated.toLocaleTimeString()}`}
            </p>
          </div>
          <Button 
            onClick={fetchData} 
            disabled={loading}
            className="gap-2"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
        </div>

        {/* Health Status */}
        <div className="mb-8">
          <div className={`inline-flex items-center gap-2 px-4 py-2 rounded-full border ${
            health === "ok" 
              ? "bg-green-500/10 border-green-500/20 text-green-500" 
              : health === "error"
              ? "bg-red-500/10 border-red-500/20 text-red-500"
              : "bg-yellow-500/10 border-yellow-500/20 text-yellow-500"
          }`}>
            <Activity className="h-4 w-4" />
            <span className="font-medium">
              System Status: {health === "ok" ? "Healthy" : health === "error" ? "Error" : "Unknown"}
            </span>
          </div>
        </div>

        {/* Metrics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <MetricsCard
            title="Raw Records"
            value={metrics?.raw_count || 0}
            icon={Database}
            description="Ingested from web sources"
          />
          <MetricsCard
            title="Enriched Records"
            value={metrics?.enriched_count || 0}
            icon={Sparkles}
            description="With sentiment & quality scores"
          />
          <MetricsCard
            title="Geolocated Records"
            value={metrics?.geolocated_count || 0}
            icon={MapPin}
            description="With geographic metadata"
          />
          <MetricsCard
            title="Canonical Groups"
            value={metrics?.canonical_count || 0}
            icon={Layers}
            description="Deduplicated record groups"
          />
        </div>

        {/* Failures Card */}
        {metrics && metrics.failures_count > 0 && (
          <div className="mb-8">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-red-500/10 border border-red-500/20 text-red-500">
              <AlertTriangle className="h-4 w-4" />
              <span className="font-medium">
                {metrics.failures_count} pipeline failures detected
              </span>
            </div>
          </div>
        )}

        {/* Tabs for different views */}
        <Tabs defaultValue="pipeline" className="space-y-6">
          <TabsList className="bg-muted/50">
            <TabsTrigger value="pipeline">Pipeline Status</TabsTrigger>
            <TabsTrigger value="charts">Analytics</TabsTrigger>
          </TabsList>

          <TabsContent value="pipeline" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <PipelineStage
                name="Ingestion"
                status={metrics && metrics.raw_count > 0 ? "completed" : "pending"}
                progress={metrics ? calculateProgress(metrics.raw_count, 1000) : 0}
                recordsProcessed={metrics?.raw_count}
              />
              <PipelineStage
                name="Enrichment"
                status={metrics && metrics.enriched_count > 0 ? "completed" : "pending"}
                progress={metrics ? calculateProgress(metrics.enriched_count, metrics.raw_count) : 0}
                recordsProcessed={metrics?.enriched_count}
              />
              <PipelineStage
                name="Geolocation"
                status={metrics && metrics.geolocated_count > 0 ? "completed" : "pending"}
                progress={metrics ? calculateProgress(metrics.geolocated_count, metrics.raw_count) : 0}
                recordsProcessed={metrics?.geolocated_count}
              />
              <PipelineStage
                name="Deduplication"
                status={metrics && metrics.canonical_count > 0 ? "completed" : "pending"}
                progress={metrics ? calculateProgress(metrics.canonical_count, metrics.raw_count) : 0}
                recordsProcessed={metrics?.canonical_count}
              />
            </div>
          </TabsContent>

          <TabsContent value="charts" className="space-y-6">
            <MetricsChart data={chartData} />
          </TabsContent>
        </Tabs>

        {/* Footer */}
        <div className="mt-12 pt-8 border-t border-border/50 text-center text-sm text-muted-foreground">
          <p>AETHER-ETL Dashboard • Enterprise-Grade Distributed Data Synthesis Engine</p>
        </div>
      </main>
    </div>
  )
}
