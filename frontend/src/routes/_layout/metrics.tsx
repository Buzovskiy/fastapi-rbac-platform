import { createFileRoute, redirect } from "@tanstack/react-router"
import { MetricsService, UsersService } from "@/client"

export const Route = createFileRoute("/_layout/metrics")({
  beforeLoad: async () => {
    const { data: user } = await UsersService.readUserMe()
    if (user.role === "member") throw redirect({ to: "/" })
  },
  loader: async () => (await MetricsService.readMetrics()).data,
  component: Metrics,
})
function Metrics() {
  const data = Route.useLoaderData()
  return (
    <div>
      <h1 className="text-2xl font-bold">Metrics</h1>
      <p>{data.status}</p>
    </div>
  )
}
