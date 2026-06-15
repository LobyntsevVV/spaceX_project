import Card from "react-bootstrap/Card";
import Button from "react-bootstrap/Button";
import { Link } from "react-router-dom";
import type { Service } from "../types/Service";
interface Props {
    service: Service;
}
const DEFAULT_IMAGE = "/images/default.jpg";
function ServiceCard({ service }: Props) {
    return (
        <Card className="service-card">
            <Card.Img
                variant="top"
                src={service.image || DEFAULT_IMAGE}
            />
            <Card.Body>
                <Card.Title>
                    {service.title}
                </Card.Title>
                <Card.Text>
                    Масса: {service.weight}
                    <br />
                    Объем: {service.volume}
                </Card.Text>
                <Button as={Link as any} to={`/services/${service.id}`}>
                    Подробнее
                </Button>
            </Card.Body>
        </Card>
    );
}
export default ServiceCard;