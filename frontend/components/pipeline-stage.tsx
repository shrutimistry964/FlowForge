import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { CheckCircle2, Circle, AlertCircle } from "lucide-react"

interface PipelineStageProps {
  name: string
  status: "completed" | "in_progress" | "pending" | "error"
  progress: number
  recordsProcessed?: number
}

export function PipelineStage({ name, status, progress, recordsProcessed }: PipelineStageProps) {
  const statusConfig = {
    completed: { icon: CheckCircle2, color: "text-green-500", label: "Completed" },
    in_progress: { icon: Circle, color: "text-blue-500", label: "In Progress" },
    pending: { icon: Circle, color: "text-muted-foreground", label: "Pending" },
    error: { icon: AlertCircle, color: "text-red-500", label: "Error" },
  }

  const config = statusConfig[status]
  const Icon = config.icon

  return (
    <Card className="border-border/50 bg-card/50 backdrop-blur-sm">
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{name}</CardTitle>
        <Badge variant={status === "error" ? "destructive" : "secondary"} className="gap-1">
          <Icon className={`h-3 w-3 ${config.color}`} />
          {config.label}
        </Badge>
      </CardHeader>
      <CardContent className="space-y-2">
        <Progress value={progress} className="h-2" />
        <div className="flex justify-between text-xs text-muted-foreground">
          <span>{progress}% complete</span>
          {recordsProcessed !== undefined && (
            <span>{recordsProcessed.toLocaleString()} records</span>
          )}
        </div>
      </CardContent>
    </Card>
  )
}
