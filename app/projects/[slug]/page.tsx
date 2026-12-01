import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ProjectImage } from "../../../components/project-image";
import { ProjectShopping } from "../../../components/project-shopping";
import { agGridLicenseKey } from "../../../lib/ag-grid-license";
import { agChartsLicenseKey } from "../../../lib/ag-charts-license";
import { getProject } from "../../../lib/api/client";
import { ownLines } from "../../../lib/kits";

// Next 15: route params arrive as a Promise.
type Props = { params: Promise<{ slug: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const project = await getProject(slug);
  return project ? { title: `${project.title} | Builders Marketplace`, description: project.summary } : {};
}

export default async function ProjectPage({ params }: Props) {
  const { slug } = await params;
  const project = await getProject(slug);
  if (!project) notFound(); // renders the 404 page with HTTP status 404
  // The header and the drawing describe the build itself; the shared kit lines only join the grid.
  const own = ownLines(project);

  return (
    <main>
      {/* The finished-build picture floats beside the title so it reads as part of the
           centred listing header, not a page hero: one small image, 250px wide. */}
      <div className="project-header">
        <div className="project-header-text">
          <h1>{project.title}</h1>
          <p>{project.summary}</p>
          <ul>
            <li>Difficulty: {project.difficulty}</li>
            <li>Time: {project.estimatedHours} hours</li>
            <li>Items: {own.length}</li>
          </ul>
        </div>
        {/* Photoreal tier if the project has earned one, else the free deterministic SVG.
            Rendering unconditionally is the scaling point: even a project with no photoreal
            image still shows a card visual at zero generation cost. */}
        <ProjectImage
          title={project.title}
          slug={project.slug}
          lineCount={own.length}
          imageUrl={project.imageUrl}
          steps={project.steps}
          materials={own.map((m) => ({ name: m.name, category: m.category }))}
        />
      </div>
      <hr />

      {/* The licence key is read here, at request time, so a change on Render needs no rebuild. */}
      <ProjectShopping
        projectId={project.id}
        slug={project.slug}
        lines={project.materials}
        currency={project.currency}
        licenseKey={agGridLicenseKey()}
        chartsLicenseKey={agChartsLicenseKey()}
      />

      <h2>Steps</h2>
      <ol className="steps">
        {project.steps.map((step) => (
          <li key={step}>{step}</li>
        ))}
      </ol>
      <hr />
      <p>
        <Link href="/">Return to the Project Index</Link>
      </p>
    </main>
  );
}
