import { redirect } from "next/navigation";

export default function Home() {
  redirect(`/${process.env.DEFAULT_SLUG ?? "cma-usa"}`);
}
